# 🔎 GitHub Issue Intelligence Agent

An AI-powered agent that transforms GitHub issues into actionable 
engineering insights using Google Agent Development Kit (ADK), 
Gemini and the GitHub REST API.

## Overview

Large software repositories receive numerous issue reports, 
making it difficult for engineers to identify recurring problems,
common themes and emerging trends.

GitHub Issue Intelligence Agent automates the initial analysis
of open GitHub issues and generates structured summaries to support
engineering investigations and issue triage.

## Key Features

- Retrieve open issues from public GitHub repositories.
- Analyse issue titles, descriptions and labels.
- Identify and group recurring issues by common themes.
- Generate structured AI-powered engineering summaries.
- Provide traceability through issue numbers and GitHub links.
- Exclude pull requests from issue analysis.
- Interactive Streamlit web interface.
- Configurable issue analysis limits.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Application development |
| Google ADK | Agent development and orchestration |
| Gemini | AI reasoning and issue analysis |
| GitHub REST API | Issue data retrieval |
| Streamlit | Interactive web interface |
| Requests | HTTP communication |

## System Architecture

```mermaid
flowchart TD
    A[User] --> B[Streamlit Web Interface]
    B --> C[Google ADK API Server]
    C --> D[GitHub Issue Intelligence Agent]
    D --> E[GitHub Issues Tool]
    E --> F[GitHub REST API]
    F --> E
    E --> D
    D <--> G[Gemini LLM]
    D --> H[Structured Issue Analysis]
    H --> B
```

## Agent Workflow

1. The user enters a GitHub repository and selects the
   number of issues to analyse.
2. Streamlit creates a new ADK session.
3. The AI agent receives the analysis request.
4. The agent invokes the GitHub issues retrieval tool.
5. The tool retrieves and structures open issue data.
6. Gemini analyses the data and identifies common themes.
7. The results are displayed in the web interface with
   references to the original GitHub issues.

## Project Structure

```text
github-issue-intelligence-agent/
│
├── github_agent/
│   ├── __init__.py
│   ├── agent.py
│   ├── github_client.py
│   └── .env              # Local only, excluded from Git
│
├── tests/
├── app.py
├── requirements.txt
├── .gitignore
└── README.md
```

## Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/ashishbhandari/github-issue-intelligence-agent.git

cd github-issue-intelligence-agent
```

### 2. Create a virtual environment

```bash
python3 -m venv .venv

source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install google-adk streamlit requests
```

### 4. Configure environment variables

Create a `.env` file inside the `github_agent` directory.

```env
GOOGLE_GENAI_USE_VERTEXAI=FALSE
GOOGLE_API_KEY=your_gemini_api_key
```

Obtain a Gemini API key from:

https://aistudio.google.com/apikey

Never commit API keys or sensitive environment variables
to version control.

### 5. Start the ADK API server

```bash
adk api_server --port 8000
```

### 6. Start the Streamlit application

Open a second terminal, activate the virtual environment
and execute:

```bash
streamlit run app.py
```

If above doesn't work then alternatively, additional settings help Streamlit work behind Cloud Shell Web Preview proxy. They are for this temporary development environment, not a production deployment configuration

```bash
streamlit run app.py \
  --server.port <8xxx> \
  --server.address 0.0.0.0 \
  --browser.serverAddress localhost \
  --server.enableCORS false \
  --server.enableXsrfProtection false
```

Open the Streamlit URL displayed in the terminal.

## Example Use Case

Repository:

```text
google/adk-python
```

Analysis request:

> Analyse the latest 10 open issues from google/adk-python.
> Group them by common themes, explain each theme and include
> issue numbers and GitHub links.

The expected output includes:

- Total number of issues analysed.
- Common technical themes.
- Summary of reported problems.
- Related issue numbers.
- Direct links to original GitHub reports.

## Engineering Applications

This project demonstrates how agentic AI can support:

- Software quality engineering.
- Automated issue triage.
- Defect trend identification.
- Engineering investigation.
- Open-source project monitoring.
- Technical decision support.

## Current Limitations

- Supports public GitHub repositories.
- Subject to GitHub API rate limits.
- Issue retrieval currently uses a single API response page.
- AI-generated conclusions should be validated before
  making engineering decisions.

## Future Enhancements

- [ ] GitHub authentication and private repository support.
- [ ] Multi-agent workflows for specialised issue analysis.
- [ ] Semantic duplicate issue detection.
- [ ] Historical issue trend analysis.
- [ ] Automated severity and priority classification.
- [ ] Jira and Confluence integration.
- [ ] Export analysis reports.
- [ ] Automated evaluation of agent responses.
- [ ] Cloud deployment.

## Learning Objectives

This project explores practical Applied AI Engineering concepts:

- Agent design and orchestration.
- LLM tool calling.
- REST API integration.
- Prompt engineering.
- Session management.
- Structured data processing.
- AI application development.
- Frontend and agent backend integration.

## Author

**Ashish Bhandari**

Exploring Applied AI Engineering, agentic AI systems and
intelligent engineering automation.

GitHub: https://github.com/ashishbhandari