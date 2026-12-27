
def evaluate_tool_call(
    events: list[dict],
    owner: str,
    repo: str,
    limit: int,
) -> dict:
    """Check whether the agent called the correct GitHub tool."""

    tool_calls = [
        part["functionCall"]
        for event in events
        for part in (event.get("content") or {}).get("parts", [])
        if isinstance(part.get("functionCall"), dict)
    ]

    expected_args = {
        "owner": owner,
        "repo": repo,
        "limit": limit,
    }

    matches = [
        call
        for call in tool_calls
        if call.get("name") == "get_github_issues"
        and call.get("args") == expected_args
    ]

    return {
        "tool_called": any(
            call.get("name") == "get_github_issues"
            for call in tool_calls
        ),
        "arguments_correct": bool(matches),
        "tool_call_count": len(tool_calls),
        "passed": len(tool_calls) == 1 and len(matches) == 1,
    }
