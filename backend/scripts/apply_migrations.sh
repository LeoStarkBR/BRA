#!/usr/bin/env bash
set -e

# Usage: ./apply_migrations.sh [DATABASE_URL]
# If DATABASE_URL argument is provided, it will be exported for the script.
if [ -n "$1" ]; then
  export DATABASE_URL="$1"
fi

# Move to backend directory
cd "$(dirname "$0")/.."

# Install requirements if available
if [ -f requirements.txt ]; then
  pip install -r requirements.txt || true
fi

# Run Alembic migrations
alembic -c alembic.ini upgrade head

echo "Migrations applied (DATABASE_URL=$DATABASE_URL)"
