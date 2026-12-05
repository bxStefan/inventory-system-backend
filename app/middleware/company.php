<?php

declare(strict_types=1);

use Psr\Http\Message\ResponseInterface as Response;
use Psr\Http\Message\ServerRequestInterface as Request;
use Psr\Http\Server\RequestHandlerInterface as Handler;
use Repositories\AccessRepository;
use Slim\Psr7\Response as SlimResponse;
use Slim\Routing\RouteContext;

/*
 * Company check, attached per route in app/config/routes.php: keeps employers and workers
 * inside their own company.
 *
 * Every id the request refers to (company_id, worker_id, room_id, item_id, team_id, task_id, in
 * the path, the query string or the body, including the workers_ids list) must belong to the
 * caller's company, otherwise the answer is 403. Ids of records that don't exist get 403 too.
 * The caller's company is read from the database, not from the token, because it can change
 * after login. Admins are not limited.
 *
 * With $self = true, a {worker_id} in the path must also be the caller's own id (their profile,
 * password and pictures), not just someone in the same company.
 */
return function (AccessRepository $access, bool $self = false): Closure {
	$forbidden = function (string $description): Response {
		$response = new SlimResponse(403);
		$response->getBody()->write(json_encode([
			'status' => 403,
			'message' => 'Forbidden',
			'description' => $description,
		]));
		return $response->withHeader('Content-Type', 'application/json');
	};

	// [id name, id] pairs from one source (route arguments, query string or body)
	$collect = function (array $source) use ($access): array {
		$refs = [];
		foreach ($access->keys() as $key) {
			if (isset($source[$key]) && is_scalar($source[$key]) && is_numeric($source[$key]))
				$refs[] = [$key, (int)$source[$key]];
		}
		// lists of ids in request bodies
		foreach (['workers_ids' => 'worker_id'] as $listKey => $key) {
			if (!isset($source[$listKey]) || !is_array($source[$listKey]))
				continue;
			foreach ($source[$listKey] as $id) {
				if (is_scalar($id) && is_numeric($id))
					$refs[] = [$key, (int)$id];
			}
		}
		return $refs;
	};

	return function (Request $request, Handler $handler) use ($access, $self, $forbidden, $collect): Response {
		$token = (array)($request->getAttribute('token') ?? []);
		if (($token['role'] ?? null) === 'admin')
			return $handler->handle($request);

		$userId = (int)($token['client_id'] ?? 0);
		$args = RouteContext::fromRequest($request)->getRoute()?->getArguments() ?? [];

		if ($self && isset($args['worker_id']) && (int)$args['worker_id'] !== $userId)
			return $forbidden('You can only change your own account');

		$body = $request->getParsedBody();
		$refs = array_merge(
			[['worker_id', $userId]],
			$collect($args),
			$collect($request->getQueryParams()),
			$collect(is_array($body) ? $body : [])
		);

		$companies = $access->companiesOf($refs);
		$own = array_shift($companies);
		foreach ($companies as $company) {
			// a record that doesn't exist counts as foreign: otherwise a body could point a new room
			// or team at a company id that isn't the caller's, and ids could be probed for existence
			if ($company === null || $company !== $own)
				return $forbidden('This record belongs to another company');
		}

		return $handler->handle($request);
	};
};
