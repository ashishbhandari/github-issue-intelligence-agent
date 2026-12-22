
import requests
import sqlite3
import streamlit as st

from adk_client import analyse_issues
from database import (
    init_db,
    save_report,
    get_reports,
    get_report,
)

st.set_page_config(
    page_title="GitHub Issue Intelligence",
    page_icon="🔎",
    layout="wide",
)

init_db()

st.title("🔎 GitHub Issue Intelligence")
st.caption("Powered by Google ADK, Gemini and GitHub API")

new_tab, history_tab = st.tabs([
    "New Analysis",
    "Report History",
])


# ---------------------------------
# TAB 1: NEW ANALYSIS
# ---------------------------------

with new_tab:
    repository = st.text_input(
        "GitHub Repository",
        value="google/adk-python",
    )

    limit = st.selectbox(
        "Number of issues",
        options=[10, 20, 50],
    )

    if st.button("Analyse Issues", type="primary"):
        repo = repository.strip().strip("/")
        parts = repo.split("/")

        if len(parts) != 2 or not all(parts):
            st.error("Enter a valid owner/repository.")

        else:
            with st.spinner("Analysing GitHub issues..."):
                try:
                    result = analyse_issues(repo, limit)

                    if result == "No analysis returned.":
                        st.warning(
                            "The agent returned no report."
                        )
                    else:
                        report_id = save_report(
                            repository=repo,
                            issue_limit=limit,
                            analysis=result,
                        )

                        st.session_state["analysis"] = result
                        st.session_state["report_id"] = report_id

                        st.success(
                            f"Report #{report_id} saved!"
                        )

                except requests.RequestException as error:
                    st.error(f"ADK API error: {error}")

                except sqlite3.Error as error:
                    st.error(f"Database error: {error}")

    if "analysis" in st.session_state:
        st.subheader("Latest Analysis")
        st.markdown(st.session_state["analysis"])


# ---------------------------------
# TAB 2: REPORT HISTORY
# ---------------------------------

with history_tab:
    st.subheader("Saved Reports")

    try:
        reports = get_reports()

        if not reports:
            st.info("No reports saved yet.")

        else:
            report_options = {
                (
                    f"#{report['id']} - "
                    f"{report['repository']} "
                    f"({report['issue_limit']} issues) "
                    f"- {report['created_at']}"
                ): report["id"]
                for report in reports
            }

            selected = st.selectbox(
                "Select a report",
                options=list(report_options.keys()),
            )

            if selected:
                report_id = report_options[selected]
                report = get_report(report_id)

                if report:
                    st.caption(
                        f"Saved on {report['created_at']} UTC"
                    )
                    st.markdown(report["analysis"])

    except sqlite3.Error as error:
        st.error(f"Database error: {error}")
