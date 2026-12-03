<div align="center">

# Web system for inventory management BE

<img src="public/assets/icon.svg" alt="Inventory management system icon" width="120" height="120" />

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

The `compose.yaml` stack runs nginx → PHP 8.2-FPM → MariaDB 11.4, with the repo bind-mounted into the PHP container for live editing.

Copy `.env.example` to `.env` (and add `firebase.json`), then set the DB values for the compose network:

```dotenv
DB_DRIVER=mysql
DB_HOST=mariadb
DB_CHARSET=utf8mb4
DB_USER=inventory        # any user except root — MariaDB creates it on first start
LOCAL_STORAGE_URL=/var/www/html/public/
```

Install dependencies inside the container (so they resolve against PHP 8.2), then start the stack

```bash
  docker compose run --rm php composer install
  docker compose up -d --build
```

The API is served at `http://localhost:8000`, and MariaDB is reachable from the host on port `3306` with the `DB_USER`/`DB_PASSWORD` credentials. If something on your machine already uses `3306` (e.g. a local MySQL), set `DB_HOST_PORT` in `.env` to another port such as `3307`.

> The repo doesn't ship a database schema. Put a `.sql` dump in `docker/mariadb/init/` before the first `docker compose up` and MariaDB will import it. It only runs on an empty data volume, so use `docker compose down -v` to re-import.

Run tests in the container

```bash
  docker compose exec php vendor/bin/phpunit
```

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
  GET /swagger
```

### Regenerate the OpenAPI spec

```http
  GET /getDoc
```

Regenerates `public/swagger/openapi.json` from the PHPDoc annotations on `WebAPIController` methods.

The full endpoint reference — Users, Admins, Companies, Rooms, Items, QRCodes, Teams, Tasks, Logs, FirebaseStorage — is published through the Swagger UI above; see `app/config/routes.php` for the complete route list.

## Deployment

To build this project for deployment, run

```bash
  bin/build.sh
```

This packages a production build into a sibling `build/` directory: it copies the app source and config, runs `composer install --no-dev`, and rewrites database/URL values in the copied `.env` using `bin/build-vars.sh` (gitignored — must be created locally; see `bin/build.sh` for the expected variable names).

## Documentation

[Project documentation site](https://programatori.stud.vts.su.ac.rs/public/docs/starter-topic.html)

## Authors

- Stefan Buljic ([@bxStefan](https://github.com/bxStefan))
- Filip Kujudzic

VTS Subotica, May 2024

## License

Distributed under the terms of the [LICENSE](LICENSE) file (GPLv3) in this repository.
