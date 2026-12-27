import os
import sqlite3
import json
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

        columns = {
            row[1]
            for row in conn.execute("PRAGMA table_info(reports)")
        }

        if "source_issues" not in columns:
            conn.execute(
                "ALTER TABLE reports ADD COLUMN source_issues TEXT"
            )

        if "tool_calls" not in columns:
            conn.execute(
                "ALTER TABLE reports ADD COLUMN tool_calls TEXT"
            )


def save_report(repository, 
        issue_limit, 
        analysis, 
        db_path=None, 
        source_issues=None,
        tool_calls=None):
    """Save the report and its source issue snapshot."""
    
    issues_json = (
        json.dumps(source_issues)
        if source_issues is not None
        else None
    )
    tools_calls_json = (
        json.dumps(tool_calls)
        if tool_calls is not None
        else None
    )

    with get_connection(db_path) as conn:
        cursor = conn.execute(
            """
            INSERT INTO reports
                (repository, issue_limit, analysis, source_issues, tool_calls)
            VALUES (?, ?, ?, ?, ?)
            """,
            (repository, issue_limit, analysis, issues_json, tools_calls_json)
        )

        return cursor.lastrowid


def get_reports(db_path=None):
    """Return all saved reports, newest first."""

    with get_connection(db_path) as conn:
        conn.row_factory = sqlite3.Row

        rows = conn.execute("""
            SELECT id, repository, issue_limit, created_at
            FROM reports
            ORDER BY created_at DESC, id DESC
        """).fetchall()

        return [dict(row) for row in rows]


def get_report(report_id, db_path=None):
    """Retrieve one saved report and its source issues."""

    with get_connection(db_path) as conn:
        conn.row_factory = sqlite3.Row

        row = conn.execute(
            "SELECT * FROM reports WHERE id = ?",
            (report_id,),
        ).fetchone()

        if row is None:
            return None

        report = dict(row)

        report["source_issues"] = (
            json.loads(report["source_issues"])
            if report["source_issues"] is not None
            else None
        )
        
        report["tool_calls"] = (
            json.loads(report["tool_calls"])
            if report["tool_calls"] is not None
            else None
        )

        return report


