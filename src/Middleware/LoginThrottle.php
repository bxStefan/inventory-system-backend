<?php

declare(strict_types=1);

namespace Middleware;

use Psr\Http\Message\ResponseInterface as Response;
use Psr\Http\Message\ServerRequestInterface as Request;
use Psr\Http\Server\MiddlewareInterface;
use Psr\Http\Server\RequestHandlerInterface as Handler;
use Slim\Psr7\Response as SlimResponse;

/**
 * Route middleware for the login endpoints that slows down password guessing.
 *
 * It counts failed logins (responses whose status, in the JSON body or the HTTP status, is 401)
 * in a sliding window and answers 429 with Retry-After once a limit is reached:
 * - MAX_PER_ACCOUNT failures for the same e-mail from the same IP address;
 * - MAX_PER_IP failures from one IP address over any e-mails.
 * The limit is per IP on purpose: a per-account lock alone would let anyone lock a real user
 * out by typing wrong passwords for them. A successful login clears that account's counter.
 *
 * Counters are small JSON files in the system temp dir (no table to migrate), so they live per
 * server and reset when the temp dir is cleared. The client IP is REMOTE_ADDR, which nginx and
 * Apache set to the connecting address; X-Forwarded-For is ignored because clients can forge it.
 */
class LoginThrottle implements MiddlewareInterface
{
	private const WINDOW = 900;          // seconds a failure counts for (15 minutes)
	private const MAX_PER_ACCOUNT = 5;
	private const MAX_PER_IP = 20;

	private string $dir;

	public function __construct(?string $dir = null)
	{
		$this->dir = $dir ?? sys_get_temp_dir() . '/insys-login-throttle';
	}

	public function process(Request $request, Handler $handler): Response
	{
		$ip = (string)($request->getServerParams()['REMOTE_ADDR'] ?? 'unknown');
		$body = $request->getParsedBody();
		$email = strtolower(trim((string)(is_array($body) ? ($body['email'] ?? '') : '')));

		$accountKey = 'acct-' . hash('sha256', $ip . '|' . $email);
		$ipKey = 'ip-' . hash('sha256', $ip);
		$now = time();

		$wait = max(
			$this->waitTime($accountKey, self::MAX_PER_ACCOUNT, $now),
			$this->waitTime($ipKey, self::MAX_PER_IP, $now)
		);
		if ($wait > 0)
			return $this->tooMany($wait);

		$response = $handler->handle($request);

		$status = $this->status($response);
		if ($status === 401) {
			$this->recordFailure($accountKey, $now);
			$this->recordFailure($ipKey, $now);
		} elseif ($status === 200) {
			$this->clear($accountKey);
		}
		return $response;
	}

	/** The status the login services put in the JSON body, else the HTTP status. */
	private function status(Response $response): int
	{
		$stream = $response->getBody();
		if ($stream->isSeekable())
			$stream->rewind();
		$data = json_decode((string)$stream, true);
		return (int)(is_array($data) && isset($data['status']) ? $data['status'] : $response->getStatusCode());
	}

	/** Seconds until another attempt is allowed, 0 when it is allowed now. */
	private function waitTime(string $key, int $max, int $now): int
	{
		$failures = $this->read($key, $now);
		if (count($failures) < $max)
			return 0;
		// the oldest failures have to age out until fewer than $max remain
		return max(1, $failures[count($failures) - $max] + self::WINDOW - $now);
	}

	private function recordFailure(string $key, int $now): void
	{
		$this->update($key, function (array $failures) use ($now) {
			$failures[] = $now;
			return $failures;
		}, $now);
	}

	private function clear(string $key): void
	{
		$file = $this->file($key);
		if (is_file($file))
			@unlink($file);
	}

	/** @return int[] failure timestamps still inside the window, oldest first */
	private function read(string $key, int $now): array
	{
		$file = $this->file($key);
		if (!is_file($file))
			return [];
		$failures = json_decode((string)@file_get_contents($file), true);
		return $this->recent(is_array($failures) ? $failures : [], $now);
	}

	private function update(string $key, callable $change, int $now): void
	{
		if (!is_dir($this->dir))
			@mkdir($this->dir, 0700, true);
		$handle = @fopen($this->file($key), 'c+');
		if ($handle === false)
			return; // can't store counters: don't break logins over it
		flock($handle, LOCK_EX);
		$failures = json_decode((string)stream_get_contents($handle), true);
		$failures = $change($this->recent(is_array($failures) ? $failures : [], $now));
		ftruncate($handle, 0);
		rewind($handle);
		fwrite($handle, json_encode(array_values($failures)));
		fflush($handle);
		flock($handle, LOCK_UN);
		fclose($handle);
	}

	/** @return int[] */
	private function recent(array $failures, int $now): array
	{
		$failures = array_values(array_filter($failures, fn($t) => is_int($t) && $t > $now - self::WINDOW));
		sort($failures);
		return $failures;
	}

	private function file(string $key): string
	{
		return $this->dir . '/' . $key . '.json';
	}

	private function tooMany(int $wait): Response
	{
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
}
