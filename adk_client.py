
import os
import uuid

import requests

ADK_URL = os.getenv(
    "ADK_URL", "http://127.0.0.1:8000"
)
APP_NAME = "github_agent"
USER_ID = "streamlit_user"


def create_session() -> str:
    """Create and return an ADK session ID."""

    session_id = str(uuid.uuid4())

    response = requests.post(
        f"{ADK_URL}/apps/{APP_NAME}/users/{USER_ID}/sessions",
        json={"sessionId": session_id},
        timeout=15,
    )

    response.raise_for_status()
    return response.json()["id"]


def analyse_issues(repo: str, limit: int) -> str:
    """Request GitHub issue analysis from the ADK agent."""

    session_id = create_session()

    prompt = (
        f"Analyse the latest {limit} open issues "
        f"from {repo}. Group them by common themes, "
        "explain each theme and include issue numbers "
        "and links. State how many issues were analysed."
    )

    payload = {
        "appName": APP_NAME,
        "userId": USER_ID,
        "sessionId": session_id,
        "newMessage": {
            "role": "user",
            "parts": [{"text": prompt}],
        },
    }

    response = requests.post(
        f"{ADK_URL}/run",
        json=payload,
        timeout=180,
    )
    response.raise_for_status()

    events = response.json()

    messages = [
        part["text"]
        for event in events
        if event.get("author") == "github_issue_agent"
        for part in (event.get("content") or {}).get("parts", [])
        if "text" in part
    ]

    return messages[-1] if messages else "No analysis returned."
