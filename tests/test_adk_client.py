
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
    """Verify the final ADK response is extracted."""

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
                    {"functionCall": {"name": "get_github_issues"}}
                ]
            },
        },
        {
            "author": "github_issue_agent",
            "content": {
                "parts": [
                    {"text": "Found 10 issues grouped into 3 themes."}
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

    assert result == (
        "Found 10 issues grouped into 3 themes."
    )
