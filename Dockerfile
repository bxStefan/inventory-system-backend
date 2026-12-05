# Two images from one build: "php" (PHP-FPM running the app) and "nginx" (serves public/ and
# hands PHP requests to it). compose.yaml (production) uses both; compose.dev.yaml uses php only
# and serves public/ from the project folder.

FROM php:8.2-fpm AS php

# gd (QR codes, dompdf images) and pdo_mysql are the extensions not bundled with the base image;
# unzip lets composer extract dist archives
RUN apt-get update \
    && apt-get install -y --no-install-recommends libfreetype6-dev libjpeg62-turbo-dev libpng-dev unzip \
    && docker-php-ext-configure gd --with-freetype --with-jpeg \
    && docker-php-ext-install -j"$(nproc)" gd pdo_mysql \
    && rm -rf /var/lib/apt/lists/*

# PHP's recommended production settings (no error output, no version header), plus ours
RUN mv "$PHP_INI_DIR/php.ini-production" "$PHP_INI_DIR/php.ini"
COPY docker/php/app.ini "$PHP_INI_DIR/conf.d/zz-app.ini"

COPY --from=composer:2 /usr/bin/composer /usr/bin/composer

WORKDIR /var/www/html

# 1 leaves dev packages (PHPUnit) out; the compose files pass it from .env.
# Composer reads it from the environment
ARG COMPOSER_NO_DEV=1

# packages first, so a code change doesn't reinstall them (this layer stays cached until the lock changes)
COPY composer.json composer.lock ./
RUN composer install --no-autoloader --prefer-dist --no-interaction --no-progress

# the app runs from this copy: the project folder is not mounted
COPY . .
RUN composer dump-autoload --optimize \
    && mkdir -p public/tmp \
    && chown -R www-data:www-data public/tmp public/swagger


FROM nginx:1.27-alpine AS nginx

COPY docker/nginx/default.conf /etc/nginx/conf.d/default.conf
COPY --from=php /var/www/html/public /var/www/html/public
