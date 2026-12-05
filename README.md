<div align="center">

# Web system for inventory management BE

<img src="public/dash/assets/icon.svg" alt="Inventory management system icon" width="120" height="120" />

Web API backend for a warehouse/inventory management system. It manages companies, rooms and items, organizes workers into teams, assigns and tracks tasks (including QR-code scanning of items), and handles related notifications and file storage.

[![PHP](https://img.shields.io/badge/PHP-8.2-777BB4?logo=php&logoColor=white)](https://www.php.net/)
[![Slim Framework](https://img.shields.io/badge/Slim-4-0C9A00?logo=slim&logoColor=white)](https://www.slimframework.com/)
[![License: GPLv3](https://img.shields.io/badge/License-GPLv3-blue.svg)](LICENSE)

</div>

## Table of Contents

- [Features](#features)
- [Tech Stack](#tech-stack)
- [Installation](#installation)
- [Environment Variables](#environment-variables)
- [Run Locally](#run-locally)
- [Run with Docker](#run-with-docker)
- [Running Tests](#running-tests)
- [API Reference](#api-reference)
- [Deployment](#deployment)
- [Documentation](#documentation)
- [Authors](#authors)
- [License](#license)

## Features

- **Auth** — JWT-based login for regular users (workers) and separate admin accounts, with password reset/activation flows via email
- **Companies** — CRUD for companies, including soft-delete/restore
- **Rooms** — rooms belong to a company; deleting a room cascades to its tasks/scanned items
- **Items** — inventory items scoped to a room
- **QR Codes** — generate QR codes for items and scan them to track inventory during tasks
- **Teams** — group workers into teams per company
- **Tasks** — assign tasks to teams/workers, track status, archive completed tasks, generate PDF task reports, and send email reminders for upcoming tasks
- **File uploads** — user profile pictures and other files, stored via Firebase Storage
- **Access logs** — record and review user access activity

## Tech Stack

**Client:**

- React — see [@cofi333/inventory-system-frontend](https://github.com/cofi333/inventory-system-frontend)

**Server:**

- PHP 8.2
- Slim 4 — routing and middleware
- PHP-DI — autowired dependency injection container
- PDO / MySQL — data access
- `firebase/php-jwt` — JWT issuing/verification
- `vlucas/valitron` — request validation
- PHPMailer — SMTP email delivery
- `kreait/firebase-php` — Firebase Storage integration
- `bacon/bacon-qr-code` — QR code generation
- `dompdf` — PDF rendering for task reports
- `zircote/swagger-php` — OpenAPI/Swagger doc generation

**Web Server:**

- Apache — `.htaccess` rewrites all requests to `public/`

## Installation

Install dependencies with Composer

```bash
  composer install
```

`vendor/` is gitignored, so this step is required after every fresh clone.

## Environment Variables

To run this project, copy `.env.example` to `.env` at the repo root and fill in the following variables. You will also need a Firebase `firebase.json` service-account file in the project root (gitignored, required by `Utilities\FirebaseUtility`).

**Database:**

- `DB_DRIVER`
- `DB_HOST`
- `DB_USER`
- `DB_PASSWORD`
- `DB_NAME`
- `DB_CHARSET`

**Email (SMTP via PHPMailer):**

- `EMAIL_SMTP_SECURE`
- `EMAIL_USERNAME`
- `EMAIL_PASSWORD`
- `EMAIL_HOST`
- `EMAIL_PORT`
- `EMAIL_FROM`
- `EMAIL_FROM_USR`

**Environment / auth:**

- `IS_DEV`
- `MAIN_URL_BE`
- `MAIN_URL_FE`
- `JWT_SECRET`

**Firebase & storage:**

- `BUCKET_URL`
- `PROJECT_ID`
- `LOCAL_STORAGE_URL`

## Run Locally

Clone the project

```bash
  git clone https://github.com/bxStefan/inventory-system-backend.git
```

Go to the project directory

```bash
  cd inventory-system-backend
```

Install dependencies

```bash
  composer install
```

Start the server

```bash
  cd public && php -S localhost:8000
```

> `index.php` uses paths relative to the `public/` directory, so it must be the working directory when the server starts.

## Run with Docker

There are two stacks, both nginx → PHP 8.2-FPM → MariaDB 11.4:

- `compose.dev.yaml` for your computer: API on port 8000, MariaDB and phpMyAdmin published on `127.0.0.1`, `public/` served straight from the project folder.
- `compose.yaml` for production: see [Deploy with Docker](#deploy-with-docker).

In both, the PHP container runs the copy of the project built into its image, not the project folder: on Docker Desktop (Windows/macOS) reading code through a mounted folder made requests take up to 350 ms instead of ~15 ms. So **after changing PHP code, run `docker compose up -d --build` again**. Only `.env` and `firebase.json` are mounted (read-only). In the dev stack nginx serves `public/` from the folder, so dashboard and Swagger UI changes only need a browser refresh.

Copy `.env.example` to `.env` (and add `firebase.json`). Keep its `COMPOSE_FILE=compose.dev.yaml` line, which makes plain `docker compose` commands use the dev stack, then set the DB values for the compose network:

```dotenv
COMPOSE_FILE=compose.dev.yaml
DB_DRIVER=mysql
DB_HOST=mariadb
DB_CHARSET=utf8mb4
DB_USER=inventory        # any user except root — MariaDB creates it on first start
LOCAL_STORAGE_URL=/var/www/html/public/
```

Start the stack. The build installs the packages inside the image, against PHP 8.2; that layer is cached until `composer.lock` changes, so later rebuilds take seconds.

```bash
  docker compose up -d --build
```

The API is served at `http://localhost:8000`, and MariaDB is reachable from this machine only (bound to `127.0.0.1`) on port `3306` with the `DB_USER`/`DB_PASSWORD` credentials. If something on your machine already uses `3306` (e.g. a local MySQL), set `DB_HOST_PORT` in `.env` to another port such as `3307`.

phpMyAdmin runs at `http://localhost:8080`, also bound to `127.0.0.1` so other machines can't reach it (sign in with `DB_USER`/`DB_PASSWORD`); the admin dashboard links to it. Set `PMA_HOST_PORT` in `.env` to use another port, and update the `pma` link in `public/dash/assets/dashboard.js` to match.

> The repo doesn't ship a database schema. Put a `.sql` dump in `docker/mariadb/init/` before the first `docker compose up` and MariaDB will import it. It only runs on an empty data volume, so use `docker compose down -v` to re-import.

Run tests in the container

```bash
  docker compose exec php vendor/bin/phpunit
```

## Deploy with Docker

`compose.yaml` is the production stack. On the server, leave `COMPOSE_FILE` out of `.env` (or point it at `compose.yaml`), set `IS_DEV=false`, then:

```bash
  docker compose up -d --build
```

- nginx and PHP both run from images built from the repo (the `nginx` and `php` targets in the `Dockerfile`); nothing but `.env` and `firebase.json` is mounted.
- The API is published on `127.0.0.1:8000` only (`HTTP_PORT` in `.env` changes the port), for a reverse proxy with HTTPS on the same server, e.g. Caddy: `reverse_proxy 127.0.0.1:8000`.
- MariaDB is not published at all. phpMyAdmin is not started by default: `docker compose --profile tools up -d` starts it on `127.0.0.1:8080`; open it through an SSH tunnel (`ssh -L 8080:127.0.0.1:8080 user@server`).
- Dev packages are left out (`COMPOSER_NO_DEV` defaults to `1`), PHP uses `php.ini-production` plus `docker/php/app.ini` (OPcache never rechecks files, no `X-Powered-By`), and every container restarts after a crash or reboot.
- To update: `git pull && docker compose up -d --build`.

## Running Tests

To run all tests, run the following command

```bash
  vendor/bin/phpunit
```

To run a single test

```bash
  vendor/bin/phpunit --filter testName tests/Unit/TokenUtilityTest.php
```

## API Reference

### Get interactive API docs

```http
  GET /swagger/
```

### Get the live OpenAPI spec

```http
  GET /openapi.json
```

Builds the spec from the PHPDoc annotations on `WebAPIController` methods and returns it. This is what the Swagger UI loads, so the docs always match the running code. The result is saved to `public/swagger/openapi.json` (the copy kept in the repo), which doubles as the cache: it is rebuilt only when a PHP file under `src/` is newer than it or `MAIN_URL_BE` changes, so requests can't force a rescan. No token required.

### Conventions

- Every route is under `/api`, all lowercase, with kebab-case for multi-word segments.
- Resources are plural nouns. The HTTP method carries the action: `GET` reads, `POST` creates, `PUT` updates, `DELETE` deletes.
- IDs go in the path, nested under their parent where the relationship is real (`/api/companies/{company_id}/rooms`).
- Actions that aren't plain CRUD are a `POST` to a sub-path named for the action (`/ban`, `/unban`, `/restore`, `/end`, `/archive`, `/scan`).
- For endpoints whose JSON body also carries the ID (`company_id`, `room_id`, `item_id`, `team_id`, `task_id`, `worker_id`), the path ID wins and the body field can be left out.

### Authentication

Send the JWT from `POST /api/auth/login` (or `POST /api/auth/admin/login`) as `Authorization: Bearer <token>`. Every route under `/api` requires it, except:

- everything under `/api/auth`
- `POST /api/tasks/reminders` (called by a cron job)

The token's `role` also decides what you may call (a role check from `app/middleware/role.php` on the route, 403 otherwise). Admins may call everything.

- **Admin only:** listing, creating, editing, banning and unbanning users (`GET/POST /api/users`, `PUT /api/users/{worker_id}`, `/ban`, `/unban`), `GET /api/logs`, `POST /api/logs/access`, all of `/api/files`, all company management (`GET/POST /api/companies`, `PUT/DELETE /api/companies/{company_id}`, `/restore`) and `GET /api/rooms`.
- **Employer (or admin):** the company's rooms, teams, active workers and tasks (`/api/companies/{company_id}/...`), creating, editing and deleting rooms and items, room items and active-task checks, `POST /api/qr-codes`, all of `/api/teams`, `POST /api/tasks` and `POST /api/tasks/{task_id}/archive`.
- **Any signed-in role:** everything else (profile, pictures, password, own tasks, scanning, task status and end).

`GET /api/users/{worker_id}/archived-tasks` takes the role from the token, and workers and employers can only read their own archive.

Repeated failed sign-ins are slowed down on `POST /api/auth/login` and `POST /api/auth/admin/login`: after 5 wrong passwords for the same e-mail from one IP address, or 20 failures from one IP address in total, within 15 minutes, the API answers `429 Too Many Requests` with a `Retry-After` header (seconds) until the oldest failures are 15 minutes old. A successful sign-in clears the counter for that e-mail.

Employers and workers are also kept inside their own company: every company, worker, room, item, team or task id in the path, query string or body must belong to the caller's company, otherwise the API answers 403 (also for ids that don't exist). Profile, password and picture routes only accept the caller's own `worker_id`, and the profile can't move a user to another company. Admins are not limited.

### Endpoints

| Method | Path | Purpose |
| --- | --- | --- |
| POST | `/api/auth/login` | Log in as a worker or employer |
| POST | `/api/auth/admin/login` | Log in as an admin |
| POST | `/api/auth/register` | Register a new account |
| GET | `/api/auth/activate/{token}` | Activate an account (link from the activation email) |
| POST | `/api/auth/forgot-password` | Send a password reset email |
| POST | `/api/auth/reset-password` | Reset password with the emailed token |
| PUT | `/api/auth/temp-password` | Replace an admin-issued temporary password |
| GET | `/api/users` | List all users (admin) |
| POST | `/api/users` | Create a user (admin) |
| GET | `/api/users/{worker_id}` | Get a user's profile |
| PUT | `/api/users/{worker_id}` | Update a user (admin) |
| PUT | `/api/users/{worker_id}/profile` | Update own profile |
| PUT | `/api/users/{worker_id}/password` | Change password |
| POST | `/api/users/{worker_id}/ban` | Ban a user (admin) |
| POST | `/api/users/{worker_id}/unban` | Lift a user's ban (admin) |
| POST | `/api/users/{worker_id}/pictures` | Upload a profile picture |
| DELETE | `/api/users/{worker_id}/pictures/{picture_name}` | Delete a profile picture |
| PUT | `/api/users/{worker_id}/current-task/{task_id}` | Enroll a worker in a task |
| DELETE | `/api/users/{worker_id}/current-task` | Remove a worker from their task |
| GET | `/api/users/{worker_id}/tasks` | List a worker's active tasks |
| GET | `/api/users/{worker_id}/archived-tasks` | List archived tasks for a user (what is returned depends on the token's role) |
| GET | `/api/logs` | List access logs |
| POST | `/api/logs/access` | Record a login attempt (admin only; logins already log themselves) |
| POST | `/api/files` | Upload a file to storage |
| GET | `/api/files/{dir}` | List files in a storage directory |
| GET | `/api/files/{dir}/{file_name}` | Get a stored file by name |
| DELETE | `/api/files/{dir}/{file_name}` | Delete a file from storage |
| POST | `/api/files/{dir}/{file_name}/download/{destination_dir}` | Copy a stored file to the server's disk |
| GET | `/api/companies` | List all companies |
| POST | `/api/companies` | Add a company |
| GET | `/api/companies/{company_id}` | Get a company by id |
| PUT | `/api/companies/{company_id}` | Update a company |
| DELETE | `/api/companies/{company_id}` | Deactivate a company |
| POST | `/api/companies/{company_id}/restore` | Restore a deactivated company (admin) |
| GET | `/api/companies/{company_id}/rooms` | List a company's rooms |
| GET | `/api/companies/{company_id}/teams` | List a company's teams |
| GET | `/api/companies/{company_id}/active-workers` | List active workers in a company |
| GET | `/api/companies/{company_id}/tasks` | List a company's tasks |
| GET | `/api/rooms` | List all rooms |
| POST | `/api/rooms` | Add a room |
| PUT | `/api/rooms/{room_id}` | Update a room |
| DELETE | `/api/rooms/{room_id}` | Delete a room |
| GET | `/api/rooms/{room_id}/has-active-tasks` | Check a room for active tasks |
| GET | `/api/rooms/{room_id}/items` | List items in a room |
| POST | `/api/items` | Create items, optionally with QR codes |
| PUT | `/api/items/{item_id}` | Update an item |
| DELETE | `/api/items/{item_id}` | Delete an item |
| POST | `/api/items/{item_id}/scan` | Submit a scanned item |
| POST | `/api/qr-codes` | Generate QR codes for items |
| GET | `/api/qr-codes/scan-check?worker_id=&room_id=&task_id=&item_id=` | Check whether a scan is allowed |
| POST | `/api/teams` | Create a team |
| DELETE | `/api/teams/{team_id}` | Delete a team |
| GET | `/api/teams/{team_id}/members` | List a team's members |
| POST | `/api/teams/{team_id}/members` | Add members to a team |
| DELETE | `/api/teams/{team_id}/members/{team_member_id}` | Remove a member from a team |
| POST | `/api/tasks` | Create a task |
| POST | `/api/tasks/reminders` | Email reminders for upcoming tasks (cron) |
| GET | `/api/tasks/{task_id}/status` | Get a task's progress |
| POST | `/api/tasks/{task_id}/end` | End a task |
| POST | `/api/tasks/{task_id}/archive` | Archive an ended task |
| GET | `/api/tasks/{task_id}/report?company_id=` | Get a task report as PDF (needs the JWT: fetch it with the `Authorization` header and open the PDF blob, a plain link won't work) |

Request and response bodies are documented in the Swagger UI.

### Migrating from the old routes

The old camelCase routes were removed with no aliases, so clients (the React frontend and the task-reminder cron job) must switch to the new paths. Request and response bodies are unchanged, except for the inputs in the **Input changes** column.

| Old | New | Input changes |
| --- | --- | --- |
| `POST /api/Users/loginUser` | `POST /api/auth/login` | |
| `POST /api/Admins/loginAdmin` | `POST /api/auth/admin/login` | |
| `POST /api/Users/registerUser` | `POST /api/auth/register` | |
| `GET /api/Users/activateUserAccount/{token}` | `GET /api/auth/activate/{token}` | Activation emails sent before the change still link to the old path |
| `POST /api/Users/sendPasswordResetEmail` | `POST /api/auth/forgot-password` | |
| `POST /api/Users/resetPassword` | `POST /api/auth/reset-password` | |
| `PUT /api/Users/changeTempPassword` | `PUT /api/auth/temp-password` | |
| `GET /api/Users/getAllUsers` | `GET /api/users` | |
| `POST /api/Users/createUser` | `POST /api/users` | |
| `GET /api/Users/getUserInfo/{worker_id}` | `GET /api/users/{worker_id}` | |
| `PUT /api/Users/updateUserByAdmin` | `PUT /api/users/{worker_id}` | `worker_id` moves to the path |
| `PUT /api/Users/updateUser` | `PUT /api/users/{worker_id}/profile` | `worker_id` moves to the path |
| `POST /api/Users/setNewPassword` | **PUT** `/api/users/{worker_id}/password` | Method POST → PUT; `worker_id` moves to the path |
| `DELETE /api/Users/banUser/{worker_id}` | **POST** `/api/users/{worker_id}/ban` | Method DELETE → POST |
| `PUT /api/Users/revokeUserAccess/{worker_id}` | **POST** `/api/users/{worker_id}/unban` | Method PUT → POST |
| `POST /api/Users/uploadUserPicture/{worker_id}` | `POST /api/users/{worker_id}/pictures` | |
| `DELETE /api/Users/deleteUserPicture/{worker_id}/{userPicture}` | `DELETE /api/users/{worker_id}/pictures/{picture_name}` | |
| `GET /api/Users/enrollUserToTask/{worker_id}/{task_id}` | **PUT** `/api/users/{worker_id}/current-task/{task_id}` | Method GET → PUT |
| `GET /api/Users/removeUserFromTask/{worker_id}` | **DELETE** `/api/users/{worker_id}/current-task` | Method GET → DELETE |
| `GET /api/Tasks/getAllTasksForWorker/{worker_id}` | `GET /api/users/{worker_id}/tasks` | |
| `GET /api/Tasks/getArchivedTasksByUser/{worker_id}/{role}` | `GET /api/users/{worker_id}/archived-tasks` | `role` is taken from the JWT; a `role` query parameter is ignored |
| `GET /api/Logs/getAllLogs` | `GET /api/logs` | |
| `POST /api/Logs/logAccess` | `POST /api/logs/access` | Now needs an admin JWT |
| `POST /api/FirebaseStorage/uploadFile` | `POST /api/files` | |
| `GET /api/FirebaseStorage/getAllFilesByDir/{dir}` | `GET /api/files/{dir}` | |
| `GET /api/FirebaseStorage/getFileByName/{dir}/{fileName}` | `GET /api/files/{dir}/{file_name}` | |
| `DELETE /api/FirebaseStorage/deleteFile/{dir}/{fileName}` | `DELETE /api/files/{dir}/{file_name}` | |
| `GET /api/FirebaseStorage/downloadFile/{remoteDir}/{fileName}/{destinationDir}` | **POST** `/api/files/{dir}/{file_name}/download/{destination_dir}` | Method GET → POST |
| `GET /api/Companies/getAllCompanies` | `GET /api/companies` | |
| `POST /api/Companies/addCompany` | `POST /api/companies` | |
| `GET /api/Companies/getCompanyById/{company_id}` | `GET /api/companies/{company_id}` | |
| `PUT /api/Companies/updateCompany` | `PUT /api/companies/{company_id}` | `company_id` moves to the path |
| `DELETE /api/Companies/deleteCompany/{company_id}` | `DELETE /api/companies/{company_id}` | |
| `PUT /api/Companies/restoreCompany/{company_id}` | **POST** `/api/companies/{company_id}/restore` | Method PUT → POST |
| `GET /api/Rooms/getAllRoomsByCompanyId/{company_id}` | `GET /api/companies/{company_id}/rooms` | |
| `GET /api/Teams/getAllTeamsInCompany/{company_id}` | `GET /api/companies/{company_id}/teams` | |
| `GET /api/Teams/getActiveWorkersInCompany/{company_id}` | `GET /api/companies/{company_id}/active-workers` | |
| `GET /api/Tasks/getAllTasksByCompany/{company_id}` | `GET /api/companies/{company_id}/tasks` | |
| `GET /api/Rooms/getAllRooms` | `GET /api/rooms` | |
| `POST /api/Rooms/addRoom` | `POST /api/rooms` | |
| `PUT /api/Rooms/updateRoom` | `PUT /api/rooms/{room_id}` | `room_id` moves to the path |
| `DELETE /api/Rooms/deleteRoom/{room_id}` | `DELETE /api/rooms/{room_id}` | |
| `GET /api/Rooms/checkRoomForActiveTasks/{room_id}` | `GET /api/rooms/{room_id}/has-active-tasks` | |
| `GET /api/Items/getItemsByRoom/{room_id}` | `GET /api/rooms/{room_id}/items` | |
| `POST /api/Items/createNewItems` | `POST /api/items` | |
| `PUT /api/Items/updateItem` | `PUT /api/items/{item_id}` | `item_id` moves to the path |
| `DELETE /api/Items/deleteItem/{item_id}` | `DELETE /api/items/{item_id}` | |
| `POST /api/Items/scanItem` | `POST /api/items/{item_id}/scan` | `item_id` moves to the path |
| `POST /api/QRCodes/generateQRCodes` | `POST /api/qr-codes` | |
| `POST /api/QRCodes/checkScannedQRCode` | **GET** `/api/qr-codes/scan-check?worker_id=&room_id=&task_id=&item_id=` | Method POST → GET; the four body fields become query parameters |
| `POST /api/Teams/createNewTeam` | `POST /api/teams` | |
| `DELETE /api/Teams/deleteTeam/{team_id}` | `DELETE /api/teams/{team_id}` | |
| `GET /api/Teams/getTeamMembers/{team_id}` | `GET /api/teams/{team_id}/members` | |
| `POST /api/Teams/addTeamMembers` | `POST /api/teams/{team_id}/members` | `team_id` moves to the path |
| `DELETE /api/Teams/removeTeamMemberFromTeam/{team_id}/{team_member_id}` | `DELETE /api/teams/{team_id}/members/{team_member_id}` | |
| `POST /api/Tasks/addTask` | `POST /api/tasks` | |
| `GET /api/Tasks/notifyUsersAboutUpcomingTask` | **POST** `/api/tasks/reminders` | Method GET → POST; update the cron job (e.g. `curl -X POST`) |
| `GET /api/Tasks/taskCurrentStatus/{task_id}` | `GET /api/tasks/{task_id}/status` | |
| `POST /api/Tasks/endTask` | `POST /api/tasks/{task_id}/end` | `task_id` moves to the path |
| `POST /api/Tasks/archiveTask` | `POST /api/tasks/{task_id}/archive` | `task_id` moves to the path |
| `GET /api/Tasks/generateTaskReport/{task_id}/{company_id}` | `GET /api/tasks/{task_id}/report?company_id={company_id}` | `company_id` moves to the query string; now needs the JWT, so the frontend must fetch it instead of linking to it |
| `GET /getDoc` | removed | `GET /openapi.json` regenerates `public/swagger/openapi.json` automatically |

"Moves to the path" means the path ID is used. A matching ID still sent in the body is accepted but ignored.

## Deployment

To build this project for deployment, run

```bash
  bin/build.sh
```

This packages a production build into a sibling `build/` directory: it copies the app source and config, runs `composer install --no-dev`, and rewrites database/URL values in the copied `.env` using `bin/build-vars.sh` (gitignored — must be created locally; see `bin/build.sh` for the expected variable names).

## Documentation

Project docs: [`docs/index.html`](docs/index.html), a step-by-step guide for students covering Docker setup (and why the code is built into the image), environment variables, the architecture, the Slim app structure, swagger-php and Swagger UI, the admin dashboard, security (roles, company scoping, login throttling, ports), deployment and PHPUnit (served by GitHub Pages from the `/docs` folder).

The older Writerside docs are still in `public/docs/` and at the [legacy documentation site](https://programatori.stud.vts.su.ac.rs/public/docs/starter-topic.html).

## Authors

- Stefan Buljic ([@bxStefan](https://github.com/bxStefan))
- Filip Kujudzic

VTS Subotica, May 2024

## License

Distributed under the terms of the [LICENSE](LICENSE) file (GPLv3) in this repository.
