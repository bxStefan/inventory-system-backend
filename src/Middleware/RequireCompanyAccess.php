<?php

declare(strict_types=1);

namespace Middleware;

use Psr\Http\Message\ResponseInterface as Response;
use Psr\Http\Message\ServerRequestInterface as Request;
use Psr\Http\Server\MiddlewareInterface;
use Psr\Http\Server\RequestHandlerInterface as Handler;
use Repositories\AccessRepository;
use Slim\Psr7\Response as SlimResponse;
use Slim\Routing\RouteContext;

/**
 * Route middleware that keeps employers and workers inside their own company.
 *
 * Every id the request refers to (company_id, worker_id, room_id, item_id, team_id, task_id, in
 * the path, the query string or the body, including lists such as workers_ids) must belong to
 * the caller's company, otherwise the answer is 403. The caller's company is read from the
 * database, not from the token, because it can change after login. Admins are not limited.
 * Ids of records that don't exist also get 403, the same answer as another company's records.
 *
 * With $self, a worker_id in the path must also be the caller's own id (their profile,
 * password and pictures), not just someone in the same company.
 */
class RequireCompanyAccess implements MiddlewareInterface
{
	/** list fields in request bodies that hold ids of one kind */
	private const LIST_KEYS = ['workers_ids' => 'worker_id'];

	public function __construct(private readonly AccessRepository $access, private readonly bool $self = false)
	{
	}

	public function withSelf(): self
	{
		return new self($this->access, true);
	}

	public function process(Request $request, Handler $handler): Response
	{
		$token = (array)($request->getAttribute('token') ?? []);
		if (($token['role'] ?? null) === 'admin')
			return $handler->handle($request);

		$userId = (int)($token['client_id'] ?? 0);
		$args = RouteContext::fromRequest($request)->getRoute()?->getArguments() ?? [];

		if ($this->self && isset($args['worker_id']) && (int)$args['worker_id'] !== $userId)
			return $this->forbidden('You can only change your own account');

		$refs = [['worker_id', $userId]];
		$body = $request->getParsedBody();
		foreach ([$args, $request->getQueryParams(), is_array($body) ? $body : []] as $source)
			$this->collect($source, $refs);

		$companies = $this->access->companiesOf($refs);
		$own = array_shift($companies);
		foreach ($companies as $company) {
			// a record that doesn't exist counts as foreign: otherwise a body could point a new room
			// or team at a company id that isn't the caller's, and ids could be probed for existence
			if ($company === null || $company !== $own)
				return $this->forbidden('This record belongs to another company');
		}

		return $handler->handle($request);
	}

	/** @param array<int, array{0: string, 1: int}> $refs */
	private function collect(array $source, array &$refs): void
	{
		foreach ($this->access->keys() as $key) {
			if (isset($source[$key]) && is_scalar($source[$key]) && is_numeric($source[$key]))
				$refs[] = [$key, (int)$source[$key]];
		}
		foreach (self::LIST_KEYS as $listKey => $key) {
			if (!isset($source[$listKey]) || !is_array($source[$listKey]))
				continue;
			foreach ($source[$listKey] as $id) {
				if (is_scalar($id) && is_numeric($id))
					$refs[] = [$key, (int)$id];
			}
		}
	}

	private function forbidden(string $description): Response
	{
		$response = new SlimResponse(403);
		$response->getBody()->write(json_encode([
			'status' => 403,
			'message' => 'Forbidden',
			'description' => $description,
		]));
		return $response->withHeader('Content-Type', 'application/json');
	}
}
