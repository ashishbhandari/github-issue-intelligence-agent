
from evaluation.report_evaluator import evaluate_report


SOURCE_ISSUES = [
    {
        "number": 101,
        "url": "https://github.com/test/repo/issues/101",
    },
    {
        "number": 102,
        "url": "https://github.com/test/repo/issues/102",
    },
    {
        "number": 103,
        "url": "https://github.com/test/repo/issues/103",
    },
]


def test_valid_references():
    """All cited issues belong to the source data."""

    report = """
    Theme: Agent errors

    - https://github.com/test/repo/issues/101
    - https://github.com/test/repo/issues/102
    """

    result = evaluate_report(report, SOURCE_ISSUES)

    assert result["valid_count"] == 2
    assert result["invalid_count"] == 0
    assert result["references_valid"] is True


def test_invalid_reference():
    """Detect a link that was not in the source issues."""

    report = """
    Theme: Tool execution

    https://github.com/test/repo/issues/999
    """

    result = evaluate_report(report, SOURCE_ISSUES)

    assert result["invalid_count"] == 1
    assert result["references_valid"] is False


def test_missing_references():
    """Report without issue links fails reference validation."""

    report = "Several issues relate to agent errors."

    result = evaluate_report(report, SOURCE_ISSUES)

    assert result["cited_count"] == 0
    assert result["references_valid"] is False


def test_reference_coverage():
    """Verify the proportion of referenced source issues."""

    report = """
    https://github.com/test/repo/issues/101
    https://github.com/test/repo/issues/102
    https://github.com/test/repo/issues/103
    """

    result = evaluate_report(report, SOURCE_ISSUES)

    assert result["reference_coverage"] == 1.0


def test_detect_invalid_issue_number():
    """Detect fabricated issue IDs in AI reports."""

    report = """
    Agent problems:
    - Issue #101: Agent crashes
    - Issue #102: Tool timeout

    Security problems:
    - Issue #999: Critical vulnerability
    """

    result = evaluate_report(report, SOURCE_ISSUES)

    assert result["valid_ids"] == [101, 102]
    assert result["invalid_ids"] == [999]
    assert result["ids_valid"] is False


def test_issue_number_coverage():
    """Check how many source issues are mentioned."""

    report = """
    Agent problems:
    - Issue #101
    - Issue #102

    Session problems:
    - Issue #103
    """

    result = evaluate_report(report, SOURCE_ISSUES)

    assert result["invalid_ids"] == []
    assert result["id_coverage"] == 1.0
    assert result["ids_valid"] is True
