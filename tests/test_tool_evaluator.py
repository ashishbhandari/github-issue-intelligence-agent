from evaluation.tool_evaluator import evaluate_tool_call


def make_events(owner, repo, limit):
    return [{
        "content": {
            "parts": [{
                "functionCall": {
                    "name": "get_github_issues",
                    "args": {
                        "owner": owner,
                        "repo": repo,
                        "limit": limit,
                    },
                }
            }]
        }
    }]


def test_correct_tool_call():
    result = evaluate_tool_call(
        make_events("google", "adk-python", 20),
        "google", "adk-python", 20,
    )

    assert result["passed"] is True


def test_wrong_issue_limit():
    result = evaluate_tool_call(
        make_events("google", "adk-python", 10),
        "google", "adk-python", 20,
    )

    assert result["passed"] is False
    assert result["tool_called"] is True
    assert result["arguments_correct"] is False


def test_missing_tool_call():
    result = evaluate_tool_call(
        [],
        "google", "adk-python", 20,
    )

    assert result["passed"] is False
    assert result["tool_called"] is False
