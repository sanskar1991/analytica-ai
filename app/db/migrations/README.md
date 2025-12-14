# Migrations

Right now the project uses SQLite with simple `CREATE TABLE IF NOT EXISTS` in `app/db/models.py`.

When we switch to Postgres (or want strict schema evolution), we will add Alembic here.
