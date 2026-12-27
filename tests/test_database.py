
from database import (
    init_db,
    save_report,
    get_reports,
    get_report,
)


def test_save_and_read_report(tmp_path):
    """Store a report and retrieve it."""

    test_db = tmp_path / "test_reports.db"

    init_db(test_db)

    report_id = save_report(
        repository="google/adk-python",
        issue_limit=10,
        analysis="Three recurring issue themes.",
        db_path=test_db,
    )

    report = get_report(report_id, test_db)

    assert report["id"] == report_id
    assert report["repository"] == "google/adk-python"
    assert report["issue_limit"] == 10
    assert report["analysis"] == (
        "Three recurring issue themes."
    )
    assert report["created_at"]


def test_report_history(tmp_path):
    """Verify saved reports are listed newest first."""

    test_db = tmp_path / "test_reports.db"
    init_db(test_db)

    first_id = save_report(
        "google/adk-python",
        10,
        "First report",
        test_db,
    )

    second_id = save_report(
        "google/adk-python",
        20,
        "Second report",
        test_db,
    )

    reports = get_reports(test_db)

    assert len(reports) == 2
    assert reports[0]["id"] == second_id
    assert reports[1]["id"] == first_id


def test_missing_report(tmp_path):
    """Return None for a report that doesn't exist."""

    test_db = tmp_path / "test_reports.db"
    init_db(test_db)

    result = get_report(999, test_db)

    assert result is None


def test_save_report_with_source_issues(tmp_path):
    """Verify the original GitHub data is saved."""

    test_db = tmp_path / "test_reports.db"
    init_db(test_db)

    source_issues = [
        {
            "number": 101,
            "title": "Agent error",
            "url": "https://github.com/test/repo/issues/101",
        }
    ]

    report_id = save_report(
        repository="test/repo",
        issue_limit=10,
        analysis="Issue #101 is an agent error.",
        db_path=test_db,
        source_issues=source_issues,
    )

    report = get_report(report_id, test_db)

    assert report["source_issues"] == source_issues


def test_save_report_with_tool_calls(tmp_path):
    """Persist and reload ADK tool-call metadata."""

    test_db = tmp_path / "test_reports.db"
    init_db(test_db)

    tool_calls = [{
        "name": "get_github_issues",
        "args": {
            "owner": "google",
            "repo": "adk-python",
            "limit": 20,
        }
    }]

    report_id = save_report(
        repository="google/adk-python",
        issue_limit=20,
        analysis="Agent issue summary.",
        db_path=test_db,
        source_issues=[],
        tool_calls=tool_calls,
    )

    report = get_report(report_id, test_db)

    assert report["tool_calls"] == tool_calls