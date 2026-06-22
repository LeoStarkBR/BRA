Política Transparente Brasil - backend scaffold

Use: poetry install && uvicorn backend.main:app --reload

Migrations (Postgres)

1. Ensure DATABASE_URL environment variable points to your Postgres (async) instance, eg:
   export DATABASE_URL=postgresql+asyncpg://ptb:ptb@localhost:5432/ptb

2. Install dependencies (if not using poetry):
   pip install -r requirements.txt

3. Apply migrations (from project root):
   ./backend/scripts/apply_migrations.sh "$DATABASE_URL"

This script will run alembic using backend/alembic.ini and fall back to the DATABASE_URL in backend/core/config.py if not provided.
