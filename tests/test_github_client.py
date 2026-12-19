from unittest.mock import Mock
import requests

from github_agent.github_client import get_github_issues


def test_get_github_issues_success(monkeypatch):
    """Verify issue extraction and pull request filtering."""

    fake_data = [
        {
            "number": 101,
            "title": "Agent crashes",
            "body": "Error during execution",
            "labels": [{"name": "bug"}],
            "html_url": "https://github.com/test/repo/issues/101",
        },
        {
            "number": 102,
            "title": "Update documentation",
            "body": None,
            "labels": [],
            "html_url": "https://github.com/test/repo/issues/102",
        },
        {
            "number": 103,
            "title": "Pull request",
            "body": "Code change",
            "labels": [],
            "html_url": "https://github.com/test/repo/pull/103",
            "pull_request": {},
        },
    ]

    fake_response = Mock()
    fake_response.json.return_value = fake_data
    fake_response.raise_for_status.return_value = None

    def fake_get(url, **kwargs):
        assert url == (
            "https://api.github.com/repos/test/repo/issues"
        )
        return fake_response

    monkeypatch.setattr(requests, "get", fake_get)

    result = get_github_issues(
        owner="test",
        repo="repo",
        limit=10,
    )

    assert result["status"] == "success"
    assert result["count"] == 2
    assert result["issues"][0]["number"] == 101
    assert result["issues"][0]["labels"] == ["bug"]
    assert result["issues"][1]["body"] == ""


def test_invalid_issue_limit():
    """Reject unsupported issue limits."""

    result = get_github_issues(
        owner="test",
        repo="repo",
        limit=200,
    )

    assert result["status"] == "error"


def test_github_api_failure(monkeypatch):
    """Handle a failed GitHub request."""

    def fake_get(*args, **kwargs):
        raise requests.exceptions.ConnectionError(
            "GitHub unavailable"
        )

    monkeypatch.setattr(requests, "get", fake_get)

    result = get_github_issues(
        owner="test",
        repo="repo",
        limit=10,
    )

    assert result["status"] == "error"
    assert "GitHub unavailable" in result["message"]
