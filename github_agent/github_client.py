import requests

def get_github_issues (owner : str, repo :str,limit :int=10) -> dict:
    """Retrieve open issues from a public GitHub repository."""
    if not owner or not repo or not 1 <= limit <= 100:
        return {
            "status": "error",
            "message": "Invalid repository or issue limit"
        }

    url = f"https://api.github.com/repos/{owner}/{repo}/issues"

    try:
        response = requests.get(
            url,
            params={
                "state": "open",
                "per_page": 100
            },
            headers={
                "Accept": "application/vnd.github+json"
            },
            timeout=15
        )
        response.raise_for_status()

        data = response.json()
        
        # GitHub's issues API also returns pull requests
        issues = [
            {
                "number": item["number"],
                "title": item["title"],
                "body": (item.get("body") or "")[:2000],
                "labels": [
                    label["name"]
                    for label in item.get("labels", [])
                ],
                "url": item["html_url"]
            }
            for item in data
            if "pull_request" not in item
        ][:limit]

        return {
            "status": "success",
            "repository": f"{owner}/{repo}",
            "count": len(issues),
            "issues": issues
        }

    except requests.RequestException as error:
        return {
            "status": "error",
            "message": str(error)
        }


if __name__ == "__main__":
    result = get_github_issues(
        owner="google",
        repo="adk-python",
        limit=10
    )

    if result["status"] == "success":
        for issue in result["issues"]:
            print(
                f"#{issue['number']} - {issue['title']}"
            )
    else:
        print(result["message"])