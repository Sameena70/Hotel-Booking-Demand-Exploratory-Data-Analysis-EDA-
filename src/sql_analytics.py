"""SQL analytics layer using Python's built-in sqlite3 engine."""

import logging
import sqlite3
from pathlib import Path

import pandas as pd


def run_sql_analytics(
    df: pd.DataFrame, sql_file: Path, stats_dir: Path, logger: logging.Logger
) -> None:
    """Execute analytical SQL queries against an in-memory SQLite table."""
    if not sql_file.exists():
        logger.warning("SQL file not found: %s", sql_file)
        return

    stats_dir.mkdir(parents=True, exist_ok=True)
    queries = [q.strip() for q in sql_file.read_text(encoding="utf-8").split(";") if q.strip()]

    with sqlite3.connect(":memory:") as conn:
        df.to_sql("hotel_bookings", conn, index=False, if_exists="replace")
        if len(queries) >= 1:
            pd.read_sql_query(queries[0], conn).to_csv(
                stats_dir / "sql_segments_by_year.csv", index=False
            )
        if len(queries) >= 2:
            pd.read_sql_query(queries[1], conn).to_csv(
                stats_dir / "sql_top_countries.csv", index=False
            )

    logger.info("Executed %d SQL analytics queries and saved outputs to %s", len(queries), stats_dir)
