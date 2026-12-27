
import requests
import sqlite3
import streamlit as st
from evaluation.report_evaluator import evaluate_report
from evaluation.tool_evaluator import evaluate_tool_call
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
                    analysis = result["analysis"]
                    source_issues = result["source_issues"]
                    tool_calls = result["tool_calls"]

                    if not source_issues:
                        st.warning("No source issues were returned.")
                    else:
                        evaluation = evaluate_report(
                            analysis,
                            source_issues,
                        )

                        report_id = save_report(
                            repository=repo,
                            issue_limit=limit,
                            analysis=analysis,
                            source_issues=source_issues,
                            tool_calls=tool_calls,
                        )

                        st.session_state["analysis"] = analysis
                        st.session_state["report_id"] = report_id
                        st.session_state["evaluation"] = evaluation

                        st.success(f"Report #{report_id} saved!")

                    # if result == "No analysis returned.":
                    #     st.warning(
                    #         "The agent returned no report."
                    #     )
                    # else:
                    #     report_id = save_report(
                    #         repository=repo,
                    #         issue_limit=limit,
                    #         analysis=result,
                    #     )

                    #     st.session_state["analysis"] = result
                    #     st.session_state["report_id"] = report_id

                    #     st.success(
                    #         f"Report #{report_id} saved!"
                    #     )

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
                    st.divider()
                    st.subheader("AI Evaluation Results")

                    source_issues = report["source_issues"]

                    if source_issues is None:
                        st.info(
                            "This report was saved before source snapshots "
                            "were introduced, so it cannot be evaluated "
                            "against its original GitHub data."
                        )
                    else:
                        scores = evaluate_report(
                            report["analysis"],
                            source_issues,
                        )

                        col1, col2, col3 = st.columns(3)

                        col1.metric(
                            "Valid Issue IDs",
                            len(scores["valid_ids"]),
                        )

                        col2.metric(
                            "Invalid Issue IDs",
                            len(scores["invalid_ids"]),
                        )

                        col3.metric(
                            "ID Coverage",
                            f'{scores["id_coverage"]:.0%}',
                        )

                        if scores["invalid_ids"]:
                            st.error(
                                f'Invalid IDs: {scores["invalid_ids"]}'
                            )
                        elif scores["ids_valid"]:
                            st.success(
                                "All detected issue references belong "
                                "to the source snapshot."
                            )
                        else:
                            st.warning(
                                "No valid issue references were detected."
                            )

                        if scores["invalid_urls"]:
                            st.error(
                                "Invalid issue links: "
                                + ", ".join(scores["invalid_urls"])
                            )

                    st.divider()
                    st.subheader("Agent Behaviour Evaluation")

                    if report["tool_calls"] is None:
                        st.info(
                            "Tool-call history is unavailable for this older report."
                        )
                    else:
                        owner, repo_name = report["repository"].split("/", 1)

                        saved_events = [
                            {
                                "content": {
                                    "parts": [
                                        {"functionCall": call}
                                    ]
                                }
                            }
                            for call in report["tool_calls"]
                        ]

                        tool_scores = evaluate_tool_call(
                            events=saved_events,
                            owner=owner,
                            repo=repo_name,
                            limit=report["issue_limit"],
                        )

                        col1, col2, col3 = st.columns(3)

                        col1.metric(
                            "GitHub Tool Called",
                            "Yes" if tool_scores["tool_called"] else "No"
                        )

                        col2.metric(
                            "Arguments Correct",
                            "Yes" if tool_scores["arguments_correct"] else "No"
                        )

                        col3.metric(
                            "Tool Calls",
                            tool_scores["tool_call_count"]
                        )

                        if tool_scores["passed"]:
                            st.success("Agent behaviour evaluation passed.")
                        else:
                            st.warning(
                                "The recorded tool calls did not match "
                                "the expected single-tool execution."
                            )

                        with st.expander("View actual ADK tool calls"):
                            st.json(report["tool_calls"])

    except sqlite3.Error as error:
        st.error(f"Database error: {error}")
