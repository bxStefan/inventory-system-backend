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

COPY composer.json composer.lock ./
RUN composer install --no-dev --no-autoloader --prefer-dist --no-interaction --no-progress

COPY . .
RUN composer dump-autoload --optimize \
    && mkdir -p public/tmp \
    && chown -R www-data:www-data public/tmp

# keeps the vendor volume in step with composer.lock on every start (see the script); copied out of
# /var/www/html so the bind mount in compose.yaml can't hide it or drop its executable bit
COPY docker/php/entrypoint.sh /usr/local/bin/insys-entrypoint
RUN chmod +x /usr/local/bin/insys-entrypoint
ENTRYPOINT ["insys-entrypoint"]
CMD ["php-fpm"]
