
import re


def evaluate_report(
    report: str,
    source_issues: list[dict],
) -> dict:
    """Validate AI issue references against source data."""

    # Issue numbers returned by the GitHub API.
    valid_ids = {
        int(issue["number"])
        for issue in source_issues
    }

    # Extract issue URLs cited in the report.
    cited_urls = set(
        re.findall(
            r"https://github\.com/[\w.-]+/[\w.-]+/issues/\d+",
            report,
        )
    )

    # Also find standalone references like #101.
    mentioned_ids = {
        int(number)
        for number in re.findall(r"#(\d+)\b", report)
    }

    # Extract issue IDs from cited URLs.
    linked_ids = {
        int(url.rsplit("/", 1)[-1])
        for url in cited_urls
    }

    # Combine standalone IDs and IDs from links.
    cited_ids = mentioned_ids | linked_ids

    # Validate URLs against the exact source URLs.
    valid_urls = {
        issue["url"].rstrip("/")
        for issue in source_issues
    }

    invalid_urls = cited_urls - valid_urls

    # Validate issue IDs.
    correct_ids = cited_ids & valid_ids
    invalid_ids = cited_ids - valid_ids

    coverage = (
        len(correct_ids) / len(valid_ids)
        if valid_ids else 0.0
    )

    return {
        "source_count": len(valid_ids),
        "cited_count": len(cited_urls),
        "valid_count": len(cited_urls & valid_urls),
        "invalid_count": len(invalid_urls),
        "invalid_urls": sorted(invalid_urls),
        "reference_coverage": round(
            len(cited_urls & valid_urls) / len(valid_urls), 2
        ) if valid_urls else 0.0,
        "references_valid": (
            bool(cited_urls) and not invalid_urls
        ),
        "cited_ids": sorted(cited_ids),
        "valid_ids": sorted(correct_ids),
        "invalid_ids": sorted(invalid_ids),
        "id_coverage": round(coverage, 2),
        "ids_valid": bool(cited_ids)
                     and not invalid_ids
                     and not invalid_urls,
    }
