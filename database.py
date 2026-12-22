import os
import sqlite3
from pathlib import Path

DB_PATH = Path(
    os.getenv(
        "REPORTS_DB_PATH",
        Path(__file__).resolve().parent / "reports.db"
    )
)


def get_connection(db_path=None):
    """Open a connection to the SQLite database."""
    return sqlite3.connect(
        str(db_path or DB_PATH),
        timeout=10
    )


def init_db(db_path=None):
    """Create the reports table if it doesn't exist."""

    with get_connection(db_path) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS reports (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                repository TEXT NOT NULL,
                issue_limit INTEGER NOT NULL,
                analysis TEXT NOT NULL,
                created_at TEXT NOT NULL
                    DEFAULT (strftime(
                        '%Y-%m-%dT%H:%M:%fZ',
                        'now'
                    ))
            )
        """)


def save_report(repository, issue_limit, analysis, db_path=None):
    """Save an AI analysis and return its new report ID."""

    with get_connection(db_path) as conn:
        cursor = conn.execute(
            """
            INSERT INTO reports
                (repository, issue_limit, analysis)
            VALUES (?, ?, ?)
            """,
            (repository, issue_limit, analysis)
        )

        return cursor.lastrowid


def get_reports(db_path=None):
    """Return saved reports, newest first."""

    with get_connection(db_path) as conn:
        conn.row_factory = sqlite3.Row

        rows = conn.execute("""
            SELECT id, repository, issue_limit, created_at
            FROM reports
            ORDER BY created_at DESC, id DESC
        """).fetchall()

        return [dict(row) for row in rows]


def get_report(report_id, db_path=None):
    """Retrieve one saved report by its ID."""

    with get_connection(db_path) as conn:
        conn.row_factory = sqlite3.Row

        row = conn.execute(
            "SELECT * FROM reports WHERE id = ?",
            (report_id,)
        ).fetchone()

        return dict(row) if row else None
