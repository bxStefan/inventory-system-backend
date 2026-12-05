<?php

declare(strict_types=1);

namespace Middleware;

use Psr\Http\Message\ResponseInterface as Response;
use Psr\Http\Message\ServerRequestInterface as Request;
use Psr\Http\Server\MiddlewareInterface;
use Psr\Http\Server\RequestHandlerInterface as Handler;
use Slim\Psr7\Response as SlimResponse;

/**
 * Route middleware that lets a request through only when the JWT's "role" claim is one of the
 * allowed roles ("admin", "employer", "worker"). It relies on JwtAuthentication
 * (app/middleware/authorization.php) having already put the decoded token in the "token"
 * request attribute, so attach it only to routes under $authPath that are not in $ignorePath.
 */
class RequireRole implements MiddlewareInterface
{
	/** @var string[] */
	private array $roles;

	public function __construct(string ...$roles)
	{
		$this->roles = $roles;
	}

	public function process(Request $request, Handler $handler): Response
	{
		$token = (array)($request->getAttribute('token') ?? []);
		$role = $token['role'] ?? null;

		if (is_string($role) && in_array($role, $this->roles, true))
			return $handler->handle($request);

		$response = new SlimResponse(403);
		$response->getBody()->write(json_encode([
			'status' => 403,
			'message' => 'Forbidden',
			'description' => 'Your account is not allowed to use this endpoint',
		]));
		return $response->withHeader('Content-Type', 'application/json');
	}
}
