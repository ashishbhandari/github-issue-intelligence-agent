
import uuid

import requests
import streamlit as st

ADK_URL = "http://127.0.0.1:8000"
APP_NAME = "github_agent"
USER_ID = "streamlit_user"

st.set_page_config(
    page_title="GitHub Issue Intelligence",
    page_icon="🔎",
    layout="wide",
)

st.title("🔎 GitHub Issue Intelligence")
st.write("Analyse GitHub issues using Google ADK and Gemini.")

# -------------------------------
# User inputs
# -------------------------------

repository = st.text_input(
    "GitHub Repository",
    value="google/adk-python",
    help="Enter owner/repository",
)

limit = st.selectbox(
    "Number of issues",
    options=[10, 20, 50],
)

# -------------------------------
# ADK communication
# -------------------------------

def create_session():
    session_id = str(uuid.uuid4())

    url = (
        f"{ADK_URL}/apps/{APP_NAME}/"
        f"users/{USER_ID}/sessions"
    )

    response = requests.post(
        url,
        json={"sessionId": session_id},
        timeout=15,
    )

    response.raise_for_status()
    return response.json()["id"]


def analyse_issues(repo, issue_limit):
    session_id = create_session()

    prompt = (
        f"Analyse the latest {issue_limit} open issues "
        f"from {repo}. Group them by common themes, "
        "explain each theme and include issue numbers "
        "and GitHub links. State how many issues "
        "were actually analysed."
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

    # Extract text from agent responses,
    # ignoring tool-call and tool-result events.
    messages = [
        part["text"]
        for event in events
        if event.get("author") == "github_issue_agent"
        for part in event.get("content", {}).get("parts", [])
        if "text" in part
    ]

    return messages[-1] if messages else "No analysis returned."


# -------------------------------
# Analyse button
# -------------------------------

if st.button("Analyse Issues", type="primary"):
    parts = repository.strip().strip("/").split("/")

    if len(parts) != 2 or not all(parts):
        st.error("Enter a repository as owner/repository.")
    else:
        with st.spinner("Analysing GitHub issues..."):
            try:
                result = analyse_issues(
                    repository.strip(),
                    limit,
                )
                st.session_state["analysis"] = result

            except requests.RequestException as error:
                st.error(f"API request failed: {error}")

if "analysis" in st.session_state:
    st.subheader("AI Analysis Result")
    st.markdown(st.session_state["analysis"])
