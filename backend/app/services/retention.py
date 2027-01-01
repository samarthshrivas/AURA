"""Retention cleanup for expired run data."""

import sqlite3
from datetime import UTC, datetime, timedelta

from app.core.limits import RETENTION_DAYS


def purge_expired_data(
    connection: sqlite3.Connection, *, retention_days: int = RETENTION_DAYS
) -> dict[str, int]:
    """Delete events, checkpoints, and runs older than the retention window."""
    if retention_days < 0:
        raise ValueError("retention_days must be non-negative")
    cutoff = (datetime.now(UTC) - timedelta(days=retention_days)).strftime("%Y-%m-%dT%H:%M:%SZ")
    with connection:
        events = connection.execute(
            "DELETE FROM run_events WHERE created_at < ?", (cutoff,)
        ).rowcount
        checkpoints = connection.execute(
            "DELETE FROM run_checkpoints WHERE created_at < ?", (cutoff,)
        ).rowcount
        runs = connection.execute(
            "DELETE FROM research_runs WHERE created_at < ?", (cutoff,)
        ).rowcount
    return {"events": events, "checkpoints": checkpoints, "runs": runs}


def main() -> None:
    from app.core.database import connect

    with connect() as connection:
        deleted = purge_expired_data(connection)
    print(f"Purged expired data: {deleted}")


if __name__ == "__main__":
    main()
