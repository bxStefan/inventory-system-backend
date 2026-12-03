<?php

 #region PDO Options
	$pdoOptions = [
		PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION,
		PDO::ATTR_DEFAULT_FETCH_MODE => PDO::FETCH_ASSOC,
		PDO::ATTR_EMULATE_PREPARES => false
	];
 #endregion

 #region Authorization config
	/*
	 * Read by Tuupola\Middleware\JwtAuthentication (app/middleware/authorization.php).
	 * Each entry is used as a regular expression anchored at the start of the path and
	 * matches that path plus anything below it ("/api" covers "/api/users/5").
	 * Matching is case-sensitive and ignores the HTTP method.
	 * Everything under /api needs a JWT unless it matches an $ignorePath entry.
	 */
	$authPath = [
		"/api"
	];

	$ignorePath = [
		"/api/auth",                     // login, admin login, register, activation, password reset, temp password
		"/api/logs/access",              // record a login attempt
		"/api/tasks/reminders",          // cron: email reminders for upcoming tasks
		"/api/tasks/[0-9]+/report"       // task report PDF
	];
 #endregion

 #region ServiceProviders
	$serviceProviders = [
		\Providers\FirebaseServiceProvider::class
	];
 #endregion
