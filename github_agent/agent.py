from google.adk.agents import Agent
from .github_client import get_github_issues

root_agent =Agent(
    name="github_issue_agent",
    model="gemini-3.5-flash-lite",
    description="AI agent for analysing GitHub issues.",
    instruction="""
    You are a GitHub Issue Intelligence Assistant.

    When a user asks about a GitHub repository:

    1. Call get_github_issues to retrieve open issues.
    2. Analyse issue titles, descriptions and labels.
    3. Identify recurring themes.
    4. Summarise the main problems clearly.
    5. Include GitHub issue numbers and URLs.
    6. Do not invent issues or unsupported root causes.
    7. Clearly state the number of issues analysed.
    """,
    tools=[get_github_issues]
)