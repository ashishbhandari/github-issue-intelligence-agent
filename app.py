import requests
import streamlit as st

from adk_client import analyse_issues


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
