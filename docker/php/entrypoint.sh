#!/bin/sh
# Start script of the php container. vendor/ is a Docker volume (see compose.yaml), which Docker
# fills from the image only the first time, so a rebuild alone would keep old packages. Here the
# container compares composer.lock with what vendor/ was installed from and runs composer install
# only when they differ: changed packages arrive with a rebuild or restart, an unchanged lock
# costs nothing. Set COMPOSER_NO_DEV=1 (e.g. in .env on a server) to leave out dev packages.
set -e

cd /var/www/html
stamp=vendor/.installed-from-lock
want="$(sha1sum composer.lock | cut -d' ' -f1) no-dev=${COMPOSER_NO_DEV:-0}"

if [ ! -f vendor/autoload.php ] || [ "$(cat "$stamp" 2>/dev/null)" != "$want" ]; then
	echo "composer.lock changed since vendor/ was installed: running composer install"
	composer install --no-interaction --no-progress --prefer-dist --optimize-autoloader
	echo "$want" > "$stamp"
fi

# hand over to the base image's entrypoint, which starts php-fpm (or runs the given command)
exec docker-php-entrypoint "$@"
