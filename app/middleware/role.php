<?php

declare(strict_types=1);

use Psr\Http\Message\ResponseInterface as Response;
use Psr\Http\Message\ServerRequestInterface as Request;
use Psr\Http\Server\RequestHandlerInterface as Handler;
use Slim\Psr7\Response as SlimResponse;

/*
 * Role check, attached per route in app/config/routes.php: $role('admin') or
 * $role('admin', 'employer') gives a route middleware that lets a request through only when the
 * JWT's "role" claim is one of the given roles, and answers 403 otherwise. It reads the decoded
 * token that authorization.php puts in the "token" request attribute, so it only works on
 * routes that need a JWT.
 */
return function (string ...$roles): Closure {
	return function (Request $request, Handler $handler) use ($roles): Response {
		$token = (array)($request->getAttribute('token') ?? []);
		$role = $token['role'] ?? null;

		if (is_string($role) && in_array($role, $roles, true))
			return $handler->handle($request);

		$response = new SlimResponse(403);
		$response->getBody()->write(json_encode([
			'status' => 403,
			'message' => 'Forbidden',
			'description' => 'Your account is not allowed to use this endpoint',
		]));
		return $response->withHeader('Content-Type', 'application/json');
	};
};
