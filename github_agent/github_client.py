
import requests


def get_github_issues(
    owner: str,
    repo: str,
    limit: int = 10
) -> dict:
    """Fetch the latest open GitHub issues across pages."""

    if not owner or not repo or not 1 <= limit <= 100:
        return {
            "status": "error",
            "message": "Invalid repository or issue limit"
        }

    url = (
        f"https://api.github.com/repos/"
        f"{owner}/{repo}/issues"
    )

    issues = []
    page = 1

    try:
        while len(issues) < limit:

            response = requests.get(
                url,
                params={
                    "state": "open",
                    "sort": "created",
                    "direction": "desc",
                    "per_page": limit,
                    "page": page,
                },
                headers={
                    "Accept": "application/vnd.github+json"
                },
                timeout=15,
            )

            response.raise_for_status()
            data = response.json()

            # Extract issues, excluding pull requests.
            page_issues = [
                {
                    "number": item["number"],
                    "title": item["title"],
                    "body": (item.get("body") or "")[:2000],
                    "labels": [
                        label["name"]
                        for label in item.get("labels", [])
                    ],
                    "url": item["html_url"],
                }
                for item in data
                if "pull_request" not in item
            ]

            issues.extend(page_issues)

            # Stop when GitHub has no next page.
            links = response.links
            if not isinstance(links, dict) or "next" not in links:
                break

            page += 1

        return {
            "status": "success",
            "repository": f"{owner}/{repo}",
            "count": min(len(issues), limit),
            "issues": issues[:limit],
            "pages_fetched": page,
        }

    except requests.RequestException as error:
        return {
            "status": "error",
            "message": str(error),
        }


if __name__ == "__main__":
    result = get_github_issues(
        owner="google",
        repo="adk-python",
        limit=20,
    )

    if result["status"] == "success":
        print("Issues:", result["count"])
        print("Pages fetched:", result["pages_fetched"])

        for issue in result["issues"]:
            print(
                f"#{issue['number']} - {issue['title']}"
            )
    else:
        print(result["message"])
