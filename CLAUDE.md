# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Overview

PHP 8.2 / Slim 4 REST API backend for a warehouse/inventory management system (companies → rooms → items, tasks assigned to teams/workers, QR-code scanning, Firebase file storage, email notifications). The React frontend lives in a separate repo (`@cofi333/inventory-system-frontend`).

## Commands

```bash
composer install                 # install dependencies (vendor/ is gitignored)
cd public && php -S localhost:8000   # run dev server — index.php uses paths relative to public/, so cwd must be public/
vendor/bin/phpunit                   # run all tests (config: phpunit.xml, suite dir tests/Unit)
vendor/bin/phpunit --filter testName tests/Unit/TokenUtilityTest.php   # run a single test
```

Docker alternative (`compose.yaml`: nginx → php-fpm 8.2 → MariaDB 11.4, repo bind-mounted at `/var/www/html`):

```bash
docker compose run --rm php composer install   # vendor/ is hidden by the bind mount, so install inside the container
docker compose up -d --build                   # API on localhost:8000, MariaDB on localhost:${DB_HOST_PORT:-3306}
docker compose exec php vendor/bin/phpunit
```

In Docker, nginx (`docker/nginx/default.conf`) replaces the `.htaccess` rewrites. Compose interpolates the MariaDB credentials from the same `.env` `DB_*` vars the app reads, so `.env` needs `DB_HOST=mariadb`, `DB_DRIVER=mysql`, a non-root `DB_USER`, and `LOCAL_STORAGE_URL=/var/www/html/public/` (services write uploads to `public/tmp/` relative to FPM's cwd). PHP-FPM doesn't pass container env vars to PHP (`clear_env`), so config comes only from the `.env` file. There's no schema in the repo: `.sql` files placed in `docker/mariadb/init/` are imported on first start of an empty volume.

The project docs (written for students, successor of the Writerside docs in `public/docs/`) are static HTML pages in `docs/`, served by GitHub Pages from the `/docs` folder: `docs/index.html` is the Introduction, then chapters Getting started, Basic Slim setup, API documentation, Deployment (build script or Docker on a VPS), PHPUnit and Read more. Shared files are `docs/assets/docs.css`, `docs/assets/docs.js`, `docs/img/` (banner, logos sprite `logos.svg` from Simple Icons) and `docs/fonts/` (Oxygen and Oxygen Mono, SIL OFL, used after a locally installed copy). Code is pre-highlighted into `<span class="t-*">` and the sidebar is repeated in every page, so a new page must be added to every sidebar and to the previous/next links. `docs/assets/search-index.js` holds the text the Ctrl+K search looks through (one entry per page and per `h2` section); update it when pages change. No build step, no external assets. Keep the pages in step with setup/architecture changes. `public/docs/` holds the older Writerside build.

There is no lint/static-analysis tooling configured (no phpcs/phpstan in composer.json).

Environment config is a `.env` file at the repo root (copy from `.env.example`) plus a `firebase.json` service-account file (gitignored) required by `Utilities\FirebaseUtility`. Key vars: `DB_*` (PDO/MySQL), `EMAIL_*` (SMTP via PHPMailer), `JWT_SECRET`, `MAIN_URL_BE`/`MAIN_URL_FE` (also used for CORS), `IS_DEV` (toggles verbose error responses), `BUCKET_URL`/`PROJECT_ID`/`LOCAL_STORAGE_URL` (Firebase).

`bin/build.sh` packages a production build into `build/` at the repo root (gitignored). It must be run from inside `bin/` (`cd bin && ./build.sh`) because it does a cwd-relative `cd ../`. It copies `app public src templates .env .htaccess composer.json composer.lock firebase.json`, runs `composer install --no-dev`, then rewrites DB/URL values in the copied `.env` using `bin/build-vars.sh` (gitignored — create it by copying `bin/example.build-vars.sh`, which documents the `ENV_*` key-name vars and `NEW_*` value vars).

Swagger/OpenAPI docs are generated from PHPDoc annotations on `WebAPIController` methods via `zircote/swagger-php`'s `Generator::scan()` (`WebAPIController::buildOpenApiSpec()`). Swagger UI loads the live spec from `GET /openapi.json` (public, outside `/api`), which caches the scan in `sys_get_temp_dir()` and rebuilds when any `src/**/*.php` mtime is newer than the cache or `MAIN_URL_BE` (the spec's server URL) changes; a scan takes ~2.5 s in Docker on Windows. `GET /generate-docs` (the admin dashboard's Swagger tab calls it) writes the same spec to the committed `public/swagger/openapi.json`. The Swagger UI is served statically from `public/swagger/` (vendored `swagger-ui-dist`, currently 5.36.0). `swagger-initializer.js` is project code, not upstream: it adds an endpoint search plugin (matches path, method, summary, description, operationId, tag) and a plugin that shows request duration for error responses too (upstream only times 2xx). When upgrading Swagger UI, copy the new dist files but keep `swagger-initializer.js`, and bump the `?v=` cache keys in `index.html`. Every operation annotation is expected to have both `summary=` and `description=`.

## Architecture

**Request flow:** Apache rewrites everything to `public/index.php` (root `.htaccess` → `public/.htaccess`). `index.php` sets the timezone to `Europe/Belgrade` (affects all date logic, e.g. task deadlines and reminders), then wires up, in order: PHP-DI container (populated by `$serviceProviders` from `app/config/config.php`) → Slim app → middleware stack → routes → `$app->run()`.

**Middleware pipeline** (`app/middleware/*.php`, added in this order in `public/index.php` — Slim runs middleware LIFO, so the last one added is outermost at request time):
1. `base.php` — body parsing, `BasePathMiddleware`, routing middleware
2. `cors.php` — `tuupola/cors-middleware`, origin restricted to `MAIN_URL_FE`
3. `authorization.php` — `Tuupola\Middleware\JwtAuthentication` (provided by the `jimtools/jwt-auth` package), gated by `$authPath`/`$ignorePath` arrays defined in `app/config/config.php`. Matching is by path prefix: everything under an `$authPath` entry requires a JWT unless it also matches `$ignorePath` (`/api/auth`, `/api/logs/access`, `/api/tasks/reminders`, `/api/tasks/[0-9]+/report`). `$authPath` is `/api`, so every `/api` route requires a JWT unless it is listed in `$ignorePath`. Entries are regexes anchored at the path start that also match sub-paths; matching is case-sensitive and ignores the HTTP method.
4. `error.php` — registers a PHP error handler that converts errors to exceptions, plus a Slim default exception handler (`app/config/error-handlers.php`) that returns full exception details (type/message/file/line) when `IS_DEV` is truthy, or a generic 500 otherwise

**Layering — every feature follows the same 4-layer pattern**, one class per layer per domain (Users, Companies, Rooms, Items, QRCodes, Teams, Tasks, Logs, Admins, Firebase):
- `app/config/routes.php` maps every HTTP route (RESTful: lowercase kebab-case, plural resources, ids in the path, non-CRUD actions as `POST .../{action}`, public auth actions under `/api/auth`; the conventions are in the file header and in README's API Reference, which also has the old → new route migration table) to a method on the single `Controllers\WebAPIController` (`src/Controllers/WebAPIController.php`, ~2600 lines) — there is no per-domain controller; all OpenAPI annotations also live here as PHPDoc blocks above each method.
- `WebAPIController` has one `*Services` dependency injected per domain (constructor-injected, auto-wired by PHP-DI) and each method just extracts request data and delegates to the matching service.
- `Services\*Services` (`src/Services/`) hold business logic: input validation (via `Utilities\ValidatorUtility`, a `Valitron\Validator` wrapper), orchestration across repositories, and shaping the response array (`{status, message, description, ...}` — no custom Response DTOs).
- `Repositories\*Repository` (`src/Repositories/`) hold raw SQL via PDO, one method per query. Every repository takes a `Controllers\DatabaseController` in its constructor and calls `$this->dbConn->openConnection()` to get a fresh PDO connection per call (`src/Controllers/DatabaseController.php` — reads `DB_*` env vars, no connection pooling/reuse).

Note the misspelled class/file `Repositories\TaksRepository` (`src/Repositories/TaksRepository.php`), which backs `TasksServices`. Use that name; don't create a duplicate `TasksRepository`.

Add a new endpoint by: adding a route in `app/config/routes.php` (plus an `$ignorePath` entry in `app/config/config.php` only if it must be public) → adding a method (+ OpenAPI annotation) on `WebAPIController` → adding the logic to the relevant `*Services` class → adding the query to the relevant `*Repository` class.

**Dependency injection:** `app/config/config.php` defines `$serviceProviders` (currently just `Providers\FirebaseServiceProvider`), each implementing `Interfaces\ServiceProviderInterface` (`register(ContainerInterface)` + `boot()`). Providers are used only for services needing custom construction (e.g. `FirebaseUtility` needs a `firebase.json` service account path); everything else is autowired by PHP-DI via constructor type-hints. Namespaces map 1:1 to `src/*` directories via PSR-4 in `composer.json` (`Controllers\`, `Interfaces\`, `Models\`, `Providers\`, `Repositories\`, `Services\`, `Utilities\`).

**Cross-cutting utilities** (`src/Utilities/`):
- `ValidatorUtility` — per-endpoint validation methods (`validateNewUserData`, `validateNewRoom`, ...), returns `true` or a `{status: 400, ...}` error array
- `TokenUtility` — random tokens (password reset/activation) and JWT issuing (`firebase/php-jwt`); JWT payload differs for `role === "admin"` vs regular users
- `MailUtility` — PHPMailer SMTP wrapper; HTML templates live in `templates/email/*.html` (activation, password reset, task assignment/reminder, ban notice, team notice) and `templates/reports/TaskReport.html` (rendered via `dompdf`)
- `FirebaseUtility` — wraps `kreait/firebase-php` Storage bucket access, used by `FirebaseServices`/`FirebaseRepository` for file upload/download
- `HelperUtility` — small path-normalization helper

**Auth model:** two separate principal types — regular users (`workers`, logged in via `POST /api/auth/login`) and `Admins` (separate login endpoint `POST /api/auth/admin/login`, repository and service) — distinguished in the JWT payload by `role`. There is no role-based middleware beyond the JWT-required/ignored path lists; per-role checks happen inside individual service methods where needed.

**Testing:** only `tests/Unit/TokenUtilityTest.php` exists today. Repositories talk to a live MySQL database with no test doubles/fixtures set up, so most Service/Repository logic is currently untested — bear this in mind when asked to "run the tests," since it won't exercise most of the codebase.
