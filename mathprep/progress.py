"""Saved progress: one record per finished problem, in SQLite."""

import os
import sqlite3
from contextlib import closing
from dataclasses import dataclass
from datetime import datetime, timezone

_SCHEMA = (
    "CREATE TABLE IF NOT EXISTS progress ("
    "time TEXT NOT NULL,"
    "unit TEXT NOT NULL,"
    "level INTEGER NOT NULL,"
    "unaided INTEGER NOT NULL)"
)


@dataclass(frozen=True)
class Score:
    """How many problems a level has finished, and how many went without help."""

    finished: int
    unaided: int


def database_path() -> str:
    """MATHPREP_DB, or mathprep.db in the current folder outside a container."""
    return os.environ.get("MATHPREP_DB") or "mathprep.db"


def _connect() -> sqlite3.Connection:
    """A fresh connection per operation: requests run in several threads."""
    connection = sqlite3.connect(database_path())
    connection.execute(_SCHEMA)
    return connection


def save(unit: str, level: int, unaided: bool) -> None:
    """Record one finished problem, with the time it was finished."""
    with closing(_connect()) as connection, connection:
        connection.execute(
            "INSERT INTO progress (time, unit, level, unaided) VALUES (?, ?, ?, ?)",
            (datetime.now(timezone.utc).isoformat(timespec="seconds"), unit, level, int(unaided)),
        )


def score(unit: str) -> dict[int, Score]:
    """Finished and unaided counts per level for one unit."""
    with closing(_connect()) as connection:
        rows = connection.execute(
            "SELECT level, COUNT(*), COALESCE(SUM(unaided), 0)"
            " FROM progress WHERE unit = ? GROUP BY level ORDER BY level",
            (unit,),
        ).fetchall()
    return {level: Score(count, unaided) for level, count, unaided in rows}
