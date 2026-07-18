#!/bin/bash
# Copy this file to bin/build-vars.sh and fill in the values for your deployment target.
# bin/build-vars.sh is gitignored; bin/build.sh sources it to rewrite the DB/URL
# values in the .env file copied into the build/ output.

# --- .env key names (match the keys in .env.example; only change if you rename them) ---
ENV_DB_USER="DB_USER"
ENV_DB_PASSWD="DB_PASSWORD"
ENV_URL_FE="MAIN_URL_FE"
ENV_URL_BE="MAIN_URL_BE"
ENV_LOCAL_STORAGE_URL="LOCAL_STORAGE_URL"

# --- Values to write into the built .env for this deployment ---
NEW_DB_USER="your_production_db_user"
NEW_DB_PASSWD="your_production_db_password"
NEW_URL_FE="https://your-frontend-domain.example"
NEW_URL_BE="https://your-backend-domain.example"
NEW_LOCAL_STORAGE_URL="/var/www/inventory-system-backend"
