FROM php:8.2-fpm

# gd (QR codes, dompdf images) and pdo_mysql are the extensions not bundled with the base image;
# unzip lets composer extract dist archives
RUN apt-get update \
    && apt-get install -y --no-install-recommends libfreetype6-dev libjpeg62-turbo-dev libpng-dev unzip \
    && docker-php-ext-configure gd --with-freetype --with-jpeg \
    && docker-php-ext-install -j"$(nproc)" gd pdo_mysql \
    && rm -rf /var/lib/apt/lists/*

COPY --from=composer:2 /usr/bin/composer /usr/bin/composer

WORKDIR /var/www/html

# 1 leaves dev packages (PHPUnit) out, for servers; compose.yaml passes it from .env.
# Composer reads it from the environment
ARG COMPOSER_NO_DEV=0

# packages first, so a code change doesn't reinstall them (this layer stays cached until the lock changes)
COPY composer.json composer.lock ./
RUN composer install --no-autoloader --prefer-dist --no-interaction --no-progress

# the app runs from this copy: the project folder is not mounted (see compose.yaml)
COPY . .
RUN composer dump-autoload --optimize \
    && mkdir -p public/tmp \
    && chown -R www-data:www-data public/tmp public/swagger
