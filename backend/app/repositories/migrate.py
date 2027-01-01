"""Run pending database migrations: python -m app.repositories.migrate."""

from app.core.database import connect
from app.repositories.migrations import apply_migrations


def main() -> None:
    with connect() as connection:
        applied = apply_migrations(connection)
    if applied:
        print(f"Applied migrations: {', '.join(applied)}")
    else:
        print("Database is up to date.")


if __name__ == "__main__":
    main()
