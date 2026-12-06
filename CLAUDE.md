# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

<!-- ==================== 1. OVERVIEW ==================== -->
## 1. Overview

- **What:** PHP 8.2 / Slim 4 REST API backend for a warehouse/inventory management system.
- **Domain:** companies → rooms → items, tasks assigned to teams/workers, QR-code scanning, Firebase file storage, email notifications.
- **Frontend:** React, in a separate repo (`@cofi333/inventory-system-frontend`).
- **No lint / static analysis:** no phpcs/phpstan in `composer.json`.

<!-- ==================== 2. COMMANDS ==================== -->
## 2. Commands

```bash
composer install                     # install dependencies (vendor/ is gitignored)
cd public && php -S localhost:8000   # dev server — index.php uses paths relative to public/, so cwd must be public/
vendor/bin/phpunit                   # all tests (config: phpunit.xml, suite dir tests/Unit)
vendor/bin/phpunit --filter testName tests/Unit/TokenUtilityTest.php   # a single test

docker compose up -d --build                       # with COMPOSE_FILE=compose.dev.yaml in .env: API on localhost:8000, MariaDB on localhost:${DB_HOST_PORT:-3306}
docker compose -f compose.dev.yaml up -d --build   # the same without COMPOSE_FILE
docker compose exec php vendor/bin/phpunit
```

<!-- ==================== 3. CONFIGURATION ==================== -->
## 3. Configuration

`.env` at the repo root (copy from `.env.example`) plus a gitignored `firebase.json` service account, required by `Utilities\FirebaseUtility`.

| Var | Purpose |
|---|---|
| `DB_*` | PDO/MySQL |
| `EMAIL_*` | SMTP via PHPMailer |
| `JWT_SECRET` | JWT signing |
| `MAIN_URL_BE` / `MAIN_URL_FE` | base URLs, also used for CORS |
| `IS_DEV` | toggles verbose error responses |
| `BUCKET_URL` / `PROJECT_ID` / `LOCAL_STORAGE_URL` | Firebase |

<!-- ==================== 4. DOCKER ==================== -->
## 4. Docker

Two stacks, both nginx → php-fpm 8.2 → MariaDB 11.4:

| | `compose.dev.yaml` (development) | `compose.yaml` (production) |
|---|---|---|
| Selected by | local `.env`: `COMPOSE_FILE=compose.dev.yaml` | default |
| nginx | serves `./public` from the repo | built from the Dockerfile's `nginx` target with `public/` copied in |
| API | `localhost:8000` | `127.0.0.1:${HTTP_PORT:-8000}`, only for a reverse proxy |
| MariaDB | `localhost:${DB_HOST_PORT:-3306}` | not published |
| phpMyAdmin | `localhost:${PMA_HOST_PORT:-8080}` | behind the `tools` profile |
| `COMPOSER_NO_DEV` (build arg) | as set | defaults to 1 |
| Restart | — | every service `restart: unless-stopped` |

- phpMyAdmin is published on `127.0.0.1` only, never `0.0.0.0` (on a server: SSH tunnel). The admin dashboard links to it.
- On Windows, test production with `127.0.0.1:8000`, not `localhost`: IPv4 only, and Windows waits ~200 ms on `::1` first.
- `Dockerfile` targets `php` and `nginx`. php image: `php.ini-production` + `docker/php/app.ini` (`opcache.validate_timestamps=0`, `expose_php=Off`, 20M uploads).
- In **both** stacks php runs the project copy built into the image (`COPY . .`, packages installed at build time), not a bind mount ⇒ PHP code changes need `docker compose up -d --build` (OPcache never revalidates).
  **Why:** on Docker Desktop each file stat through a bind mount costs ~2 ms; OPcache revalidation (every 2 s) plus realpath-cache expiry made idle requests 90–350 ms instead of ~15 ms.
- Only `.env` and `firebase.json` are bind-mounted read-only (`.dockerignore` keeps them out of the image).
- In the container the Swagger cache `public/swagger/openapi.json` is written to the image copy (owned by www-data), not the repo.
- `.gitattributes` keeps `*.sh` at LF. nginx (`docker/nginx/default.conf`) replaces the `.htaccess` rewrites.
- Compose reads MariaDB credentials from the app's `.env` `DB_*`, so `.env` needs `DB_HOST=mariadb`, `DB_DRIVER=mysql`, a non-root `DB_USER`, and `LOCAL_STORAGE_URL=/var/www/html/public/` (uploads go to `public/tmp/` relative to FPM's cwd).
- PHP-FPM doesn't pass container env vars to PHP (`clear_env`) → config comes only from `.env`.
- No schema in the repo: `.sql` files in `docker/mariadb/init/` are imported on first start of an empty volume.

<!-- ==================== 5. ARCHITECTURE ==================== -->
## 5. Architecture

### 5.1 Request flow

Apache rewrites everything to `public/index.php` (root `.htaccess` → `public/.htaccess`). `index.php` sets the timezone to `Europe/Belgrade` (affects all date logic, e.g. task deadlines and reminders), then wires up: PHP-DI container (filled by `$serviceProviders` from `app/config/config.php`) → Slim app → middleware → routes → `$app->run()`.

### 5.2 App-level middleware

`app/middleware/*.php`, added in this order in `public/index.php` (Slim runs middleware LIFO: last added = outermost):

1. `base.php` — body parsing, `BasePathMiddleware`, routing middleware.
2. `cors.php` — `tuupola/cors-middleware`, origin restricted to `MAIN_URL_FE`.
3. `authorization.php` — `Tuupola\Middleware\JwtAuthentication` (package `jimtools/jwt-auth`), gated by `$authPath` / `$ignorePath` in `app/config/config.php`. `$authPath` is `/api` → every `/api` route needs a JWT unless it matches `$ignorePath` (`/api/auth`, `/api/tasks/reminders`). Entries are regexes anchored at the path start that also match sub-paths; case-sensitive; HTTP method ignored.
4. `error.php` — converts PHP errors to exceptions; Slim default handler (`app/config/error-handlers.php`) returns full details (type/message/file/line) when `IS_DEV` is truthy, a generic 500 otherwise.

Route-level middleware (`role.php`, `company.php`, `throttle.php`) lives in the same folder but is required by `app/config/routes.php` and attached per route with `->add()` — see 5.7.

### 5.3 Layering (4 layers, one class per layer per domain)

Domains: Users, Companies, Rooms, Items, QRCodes, Teams, Tasks, Logs, Admins, Firebase.

| Layer | Where | Role |
|---|---|---|
| Routes | `app/config/routes.php` | maps every HTTP route to a method on `WebAPIController` |
| Controller | `src/Controllers/WebAPIController.php` (~2600 lines) | the **single** controller; extracts request data, delegates to a service; holds all OpenAPI PHPDoc annotations |
| Services | `src/Services/*Services` | validation (`Utilities\ValidatorUtility`, a `Valitron\Validator` wrapper), orchestration across repositories, shaping the response array `{status, message, description, ...}` — no Response DTOs |
| Repositories | `src/Repositories/*Repository` | raw SQL via PDO, one method per query |

- Route conventions (RESTful): lowercase kebab-case, plural resources, ids in the path, non-CRUD actions as `POST .../{action}`, public auth under `/api/auth`. Documented in the `routes.php` header and README's API Reference (with the old → new route migration table).
- `WebAPIController` gets one `*Services` per domain, constructor-injected and autowired by PHP-DI.
- Repositories take a `Controllers\DatabaseController` and call `$this->dbConn->openConnection()` for a fresh PDO connection per call (reads `DB_*`, no pooling/reuse).
- ⚠ Misspelled `Repositories\TaksRepository` (`src/Repositories/TaksRepository.php`) backs `TasksServices`. Use that name; don't create a `TasksRepository`.

### 5.4 Adding an endpoint

1. Route in `app/config/routes.php`: `->add($company)` if it touches company data, `->add($admin)` / `->add($employer)` if only those roles may call it, and an `$ignorePath` entry in `app/config/config.php` only if it must be public.
2. Method + OpenAPI annotation on `WebAPIController`.
3. Logic in the relevant `*Services` class.
4. Query in the relevant `*Repository` class.

### 5.5 Dependency injection

- `app/config/config.php` defines `$serviceProviders` (currently just `Providers\FirebaseServiceProvider`), each implementing `Interfaces\ServiceProviderInterface` (`register(ContainerInterface)` + `boot()`). Used only for custom construction (e.g. `FirebaseUtility` needs the `firebase.json` path); everything else is autowired via constructor type-hints.
- PSR-4: namespaces map 1:1 to `src/*` (`Controllers\`, `Interfaces\`, `Models\`, `Providers\`, `Repositories\`, `Services\`, `Utilities\`).

### 5.6 Utilities (`src/Utilities/`)

- `ValidatorUtility` — per-endpoint methods (`validateNewUserData`, `validateNewRoom`, ...), return `true` or a `{status: 400, ...}` error array.
- `TokenUtility` — random tokens (password reset/activation) and JWT issuing (`firebase/php-jwt`); payload differs for `role === "admin"` vs regular users.
- `MailUtility` — PHPMailer SMTP wrapper; templates in `templates/email/*.html` (activation, password reset, task assignment/reminder, ban notice, team notice) and `templates/reports/TaskReport.html` (rendered via `dompdf`).
- `FirebaseUtility` — wraps `kreait/firebase-php` Storage, used by `FirebaseServices` / `FirebaseRepository` for upload/download.
- `HelperUtility` — small path-normalization helper.

### 5.7 Auth model

**Principals** (told apart by `role` in the JWT): regular users (`workers` table, `role` `worker` or `employer`, `POST /api/auth/login`) and admins (own endpoint `POST /api/auth/admin/login`, repository and service, `role` `admin`).

**Route-level middleware:** each file in `app/middleware/` returns a closure; `routes.php` requires them at the top.

**Roles** (`role.php`, `$role('admin')`):
- `->add($admin)` = admin only; `->add($employer)` = employer or admin; no gate = any signed-in role.
- Reads the decoded JWT from the `token` request attribute set by JwtAuthentication → only works on JWT-protected routes.
- Mirrors the frontend's `useRoleValidator` pages (admin: companies/users/logs; employer: rooms/items/teams/task-management).
- Never take a role from request input: use `$request->getAttribute('token')['role']` (see `getArchivedTasksByUser`).

**Company scoping** (`company.php`, `$company` in `routes.php`, given `Repositories\AccessRepository` from the container):
- For non-admins, every `company_id`, `worker_id`, `room_id`, `item_id`, `team_id`, `task_id` (and `workers_ids` list) in path, query or body must resolve to the caller's company, else 403 (missing records too). The caller's company is read from the DB, not the token.
- `$self` (`$companyAccess($access, true)`) also requires `{worker_id}` in the path to be the caller (profile, password, pictures). Since the body's `company_id` is checked too, users can't move themselves to another company via `PUT /api/users/{worker_id}/profile`.
- New kind of id in a new endpoint → add its lookup to `AccessRepository::COMPANY_OF`.
- Order matters: `->add($company)->add($employer)` runs the role check first (route middleware is LIFO).

**Login throttling** (`throttle.php`, `$throttle`, on both login routes):
- A body or HTTP status of 401 is a failure. 5 failures per e-mail+IP or 20 per IP within 15 minutes → 429 with `Retry-After`; a 200 clears the account counter. Client IP is `REMOTE_ADDR` only.
- Counters are JSON files in `sys_get_temp_dir()/insys-login-throttle/` (no table) → per server; in Docker reset when the php container is recreated.

<!-- ==================== 6. SWAGGER / OPENAPI ==================== -->
## 6. Swagger / OpenAPI

- Spec generated from PHPDoc on `WebAPIController` via `zircote/swagger-php`'s `Generator::scan()` (`WebAPIController::buildOpenApiSpec()`). Every operation needs both `summary=` and `description=`.
- Served at `GET /openapi.json` (public, outside `/api`), cached in the committed `public/swagger/openapi.json`: rescanned only when a `src/**/*.php` mtime is newer or its server URL no longer matches `MAIN_URL_BE` (scan ~0.6 s in Docker on Windows). Deliberately no force-rebuild endpoint (the old public `GET /generate-docs` was removed).
- Swagger UI served statically from `public/swagger/` (vendored `swagger-ui-dist`, currently 5.36.0).
- `swagger-initializer.js` is **project code**: an endpoint search plugin (path, method, summary, description, operationId, tag) and a plugin that sets each response's duration from the browser's Resource Timing entry (upstream's Date.now() timing is inflated by hidden or busy tabs, e.g. 12 ms shown as 100+ ms, and dropped for 4xx/5xx).
- Upgrading: copy the new dist files, keep `swagger-initializer.js`, bump the `?v=` cache keys in `index.html`.

<!-- ==================== 7. ADMIN PANEL ==================== -->
## 7. Admin panel (`public/dash/`)

- Static frontend: `index.html` dashboard at `/dash/`, `homepage.html` Overview, `login/index.html` sign-in at `/dash/login/`, files in `dash/assets/`. Slim routes `/`, `/login`, `/dashboard` redirect there.
- Strict CSP (`script-src 'self'`, `style-src 'self'` + Google Fonts, `frame-ancestors 'self'`), set in **both** `docker/nginx/default.conf` and `public/dash/.htaccess` (Apache) — keep them in step.
- ⇒ No inline `<script>`, `<style>`, `on*=` handlers or `style=` attributes. Each page loads `public/dash/assets/<page>.js`/`.css` (`login`, `dashboard`, `homepage`) after the shared `admin.js`/`admin.css`. Bump the `?v=` cache keys when changing them.

<!-- ==================== 8. PROJECT DOCS ==================== -->
## 8. Project docs (`docs/`)

- Static HTML for students, served by GitHub Pages from `/docs`; successor of the Writerside build in `public/docs/`. Keep pages in step with setup/architecture changes.
- **Hand-written HTML**, no build step. The Python generator (`bin/generate-docs.py`, `bin/docs-sr.py`) was removed (it is in the git history); the pages are its last output and are now edited directly. So a change usually touches several files by hand:
  - the page itself, in **both** languages;
  - the chapter tree in `docs/index.html` and `docs/sr/index.html` when a page is added, renamed or moved;
  - the previous/next links (`nav.pager`) of the neighbouring pages, and the breadcrumbs (`nav.crumbs`) of sub-pages;
  - `docs/assets/search-index.js` / `search-index.sr.js` (one entry per page and per `h2`: `p` file, `t` page title, `s` section title, `a` h2 id, `x` plain text, cut to ~700 chars);
  - the "Last modified" line of the changed pages.
- Code samples quoting project files (`.htaccess`, `bin/build.sh`, `phpunit.xml`, `app/middleware/base.php`, `app/middleware/role.php`) are copies: update them when those files change. Code is highlighted with `<span class="…">` tokens already in the HTML.
- **Shell + iframe:** `docs/index.html` (and `docs/sr/index.html`) is the only page with the top bar (search, language, theme) and the chapter tree; it shows every other page in an iframe named `doc`. Pages are just the article and "On this page". The address bar shows the open page's own URL (`security.html#roles`, the folder for the Introduction): loading it opens the page, which hands over to the shell via `index.html#/security.html#roles` (old links of that form still work), and the shell puts the page's URL back with `history.replaceState`. `docs.js` keeps the address, the window title, the current sidebar item and the language link in step, and forwards Ctrl+K and clicks from the page to the shell. Never link to `index.html` from page content (it would nest the shell).
- **Two languages:** English in `docs/`, Serbian (Latin script) in `docs/sr/` under the same file names, with its own `docs/assets/search-index.sr.js`. A content change goes into **both** languages; the Serbian is written as natural Serbian, not word for word. Keep `h2` ids identical: the globe link next to the theme button opens the other language at the same `#section` (`docs.js`), whose own UI strings switch on `<html lang>`.
- **Chapters:** Introduction (`docs/introduction.html`) · Getting started (Running with Docker, Why Docker was slow — the bind-mount/OPcache story, Running without Docker, Environment variables) · Architecture · Basic Slim setup · API documentation · Admin dashboard · Security (the attacker's view and the new-endpoint checklist; Who may call what: token, roles, company scoping, `$self`; Throttling and escaping: login throttling, escaping in the task report; The server around the API: ports bound to 127.0.0.1, less information in production, smaller fixes) · Deployment (build script or Docker on a VPS) · PHPUnit · Read more.
- **Architecture** pages: UML deployment diagrams as inline SVG (laid out by the old generator; edit coordinates by hand). Parent = what both setups share; With Docker = production VPS + local Docker stack; Bare metal with Virtualmin = Apache/PHP-FPM/MariaDB, frontend on Vercel, code over SFTP. Full-screen button per diagram, handled in `docs.js`.
- **Shared files:** `docs/assets/docs.css`, `docs/assets/docs.js`; `docs/img/` (banner, `logos.svg` sprite from Simple Icons, `dashboard-*.webp` admin screenshots — retake when the panel changes); `docs/fonts/` (Oxygen, Oxygen Mono, SIL OFL, used after a locally installed copy). Text is Poppins from Google Fonts; code stays Oxygen Mono and diagram labels Oxygen, because the diagram boxes were sized to Oxygen's measured widths.
- Theme colours in `docs.css` are plain CSS variables per theme (`data-theme` toggle or system setting), **not** `light-dark()`, which some browsers don't resolve in SVG `fill`/`stroke`.

<!-- ==================== 9. BUILD & DEPLOY ==================== -->
## 9. Production build (`bin/build.sh`)

- Packages a build into `build/` at the repo root (gitignored). Run from inside `bin/` (`cd bin && ./build.sh`) — it does a cwd-relative `cd ../`.
- Copies `app public src templates .env .htaccess composer.json composer.lock firebase.json`, runs `composer install --no-dev`, then rewrites DB/URL values in the copied `.env` using `bin/build-vars.sh` (gitignored — copy `bin/example.build-vars.sh`, which documents the `ENV_*` key-name and `NEW_*` value vars).

<!-- ==================== 10. TESTING ==================== -->
## 10. Testing

Only `tests/Unit/TokenUtilityTest.php` exists. Repositories talk to a live MySQL database with no test doubles/fixtures, so most Service/Repository logic is untested — keep in mind when asked to "run the tests".
