<?php

declare(strict_types=1);

use Psr\Http\Message\ResponseInterface as Response;
use Psr\Http\Message\ServerRequestInterface as Request;
use Psr\Http\Server\RequestHandlerInterface as Handler;
use Slim\Psr7\Response as SlimResponse;

/*
 * Login throttle, attached to the login routes in app/config/routes.php: slows down password
 * guessing.
 *
 * It counts failed logins (responses whose status, in the JSON body or the HTTP status, is 401)
 * within $window seconds and answers 429 with Retry-After once a limit is reached:
 * - $maxPerAccount failures for the same e-mail from the same IP address;
 * - $maxPerIp failures from one IP address over any e-mails.
 * The limit is per IP on purpose: a per-account lock alone would let anyone lock a real user out
 * by typing wrong passwords for them. A successful login clears that account's counter.
 *
 * Counters are small JSON files in the system temp dir (no table to migrate), so they live per
 * server and reset when the temp dir is cleared. The client IP is REMOTE_ADDR, which nginx and
 * Apache set to the connecting address; X-Forwarded-For is ignored because clients can forge it.
 */
return function (int $maxPerAccount = 5, int $maxPerIp = 20, int $window = 900): Closure {
	$dir = sys_get_temp_dir() . '/insys-login-throttle';
	$file = fn(string $key): string => "$dir/$key.json";

	// failure timestamps still inside the window, oldest first
	$recent = function (array $failures, int $now) use ($window): array {
		$failures = array_values(array_filter($failures, fn($t) => is_int($t) && $t > $now - $window));
		sort($failures);
		return $failures;
	};

	$read = function (string $key, int $now) use ($file, $recent): array {
		if (!is_file($file($key)))
			return [];
		$failures = json_decode((string)@file_get_contents($file($key)), true);
		return $recent(is_array($failures) ? $failures : [], $now);
	};

	// seconds until another attempt is allowed, 0 when it is allowed now
	$waitTime = function (string $key, int $max, int $now) use ($read, $window): int {
		$failures = $read($key, $now);
		if (count($failures) < $max)
			return 0;
		// the oldest failures have to age out until fewer than $max remain
		return max(1, $failures[count($failures) - $max] + $window - $now);
	};

	$recordFailure = function (string $key, int $now) use ($dir, $file, $recent): void {
		if (!is_dir($dir))
			@mkdir($dir, 0700, true);
		$handle = @fopen($file($key), 'c+');
		if ($handle === false)
			return; // can't store counters: don't break logins over it
		flock($handle, LOCK_EX);
		$failures = json_decode((string)stream_get_contents($handle), true);
		$failures = $recent(is_array($failures) ? $failures : [], $now);
		$failures[] = $now;
		ftruncate($handle, 0);
		rewind($handle);
		fwrite($handle, json_encode($failures));
		fflush($handle);
		flock($handle, LOCK_UN);
		fclose($handle);
	};

	// the status the login services put in the JSON body, else the HTTP status
	$status = function (Response $response): int {
		$stream = $response->getBody();
		if ($stream->isSeekable())
			$stream->rewind();
		$data = json_decode((string)$stream, true);
		return (int)(is_array($data) && isset($data['status']) ? $data['status'] : $response->getStatusCode());
	};

	return function (Request $request, Handler $handler) use ($maxPerAccount, $maxPerIp, $file, $waitTime, $recordFailure, $status): Response {
		$ip = (string)($request->getServerParams()['REMOTE_ADDR'] ?? 'unknown');
		$body = $request->getParsedBody();
		$email = strtolower(trim((string)(is_array($body) ? ($body['email'] ?? '') : '')));

		$accountKey = 'acct-' . hash('sha256', $ip . '|' . $email);
		$ipKey = 'ip-' . hash('sha256', $ip);
		$now = time();

		$wait = max($waitTime($accountKey, $maxPerAccount, $now), $waitTime($ipKey, $maxPerIp, $now));
		if ($wait > 0) {
			$minutes = (int)ceil($wait / 60);
			$response = new SlimResponse(429);
			$response->getBody()->write(json_encode([
				'status' => 429,
				'message' => 'Too Many Requests',
				'description' => "Too many failed sign-in attempts. Try again in $minutes minute" . ($minutes === 1 ? '' : 's') . '.',
			]));
			return $response
				->withHeader('Content-Type', 'application/json')
				->withHeader('Retry-After', (string)$wait);
		}

		$response = $handler->handle($request);

		$result = $status($response);
		if ($result === 401) {
			$recordFailure($accountKey, $now);
			$recordFailure($ipKey, $now);
		} elseif ($result === 200 && is_file($file($accountKey))) {
			@unlink($file($accountKey));
		}
		return $response;
	};
};
