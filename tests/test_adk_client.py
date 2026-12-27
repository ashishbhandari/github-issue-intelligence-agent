
from unittest.mock import Mock

import adk_client


def test_create_session(monkeypatch):
    """Verify the ADK session is created correctly."""

    fake_response = Mock()
    fake_response.json.return_value = {
        "id": "test-session-123"
    }

    def fake_post(url, **kwargs):
        assert url.endswith("/users/streamlit_user/sessions")
        assert "sessionId" in kwargs["json"]
        return fake_response

    monkeypatch.setattr(
        adk_client.requests,
        "post",
        fake_post,
    )

    session_id = adk_client.create_session()

    assert session_id == "test-session-123"


def test_analyse_issues(monkeypatch):
    """Verify ADK analysis and GitHub source issues are extracted."""

    monkeypatch.setattr(
        adk_client,
        "create_session",
        lambda: "test-session-123",
    )

    fake_events = [
        {
            "author": "github_issue_agent",
            "content": {
                "parts": [
                    {
                        "functionResponse": {
                            "name": "get_github_issues",
                            "response": {
                                "status": "success",
                                "count": 1,
                                "issues": [
                                    {
                                        "number": 101,
                                        "title": "Agent error",
                                        "url": (
                                            "https://github.com/"
                                            "test/repo/issues/101"
                                        ),
                                    }
                                ],
                            },
                        }
                    }
                ]
            },
        },
        {
            "author": "github_issue_agent",
            "content": {
                "parts": [
                    {
                        "text": "Found 1 issue related to agent errors."
                    }
                ]
            },
        },
    ]


    fake_response = Mock()
    fake_response.json.return_value = fake_events

    def fake_post(url, **kwargs):
        assert url.endswith("/run")
        assert kwargs["json"]["sessionId"] == "test-session-123"
        assert "google/adk-python" in (
            kwargs["json"]["newMessage"]["parts"][0]["text"]
        )
        return fake_response

    monkeypatch.setattr(
        adk_client.requests,
        "post",
        fake_post,
    )

    result = adk_client.analyse_issues(
        "google/adk-python",
        10,
    )

    assert result["analysis"] == (
        "Found 1 issue related to agent errors."
    )

    assert len(result["source_issues"]) == 1
    assert result["source_issues"][0]["number"] == 101


def test_missing_github_tool_response():
    """Reject reports without source issue evidence."""

    import pytest

    events = [{
        "author": "github_issue_agent",
        "content": {
            "parts": [{"text": "Here is my analysis."}]
        },
    }]

    with pytest.raises(ValueError):
        adk_client.extract_analysis_data(events)


def test_extract_real_tool_call():
    """Extract a GitHub tool call from ADK events."""

    events = [
        {
            "content": {
                "parts": [{
                    "functionCall": {
                        "name": "get_github_issues",
                        "args": {
                            "owner": "google",
                            "repo": "adk-python",
                            "limit": 20,
                        },
                    }
                }]
            }
        },
        {
            "content": {
                "parts": [{
                    "functionResponse": {
                        "name": "get_github_issues",
                        "response": {
                            "status": "success",
                            "issues": [{
                                "number": 101,
                                "url": "https://github.com/test/repo/issues/101",
                            }],
                        },
                    }
                }]
            }
        },
        {
            "author": "github_issue_agent",
            "content": {
                "parts": [{"text": "Issue #101 was analysed."}]
            }
        },
    ]

    result = adk_client.extract_analysis_data(events)

    assert result["tool_calls"][0]["name"] == "get_github_issues"
    assert result["tool_calls"][0]["args"]["limit"] == 20
    assert result["source_issues"][0]["number"] == 101
