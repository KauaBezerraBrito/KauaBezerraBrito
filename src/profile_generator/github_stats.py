from datetime import datetime, UTC, timedelta
from typing import Any
import requests
import os

GITHUB_API_URL = "https://api.github.com/graphql"

USER_QUERY = """
query($username: String!, $cursor: String) {
    user(login: $username) {
        createdAt
        repositories(
            first: 100,
            after: $cursor,
            privacy: PUBLIC,
            ownerAffiliations: [OWNER]
        ) {
            totalCount
            nodes {
                stargazerCount
            }
            pageInfo {
                hasNextPage
                endCursor
            }
        }
    }
}
"""

ACTIVITY_QUERY = """
query($username: String!, $from: DateTime!, $to: DateTime!) {
    user(login: $username) {
        contributionsCollection(from: $from, to: $to) {
            totalCommitContributions
            totalPullRequestContributions
            totalRepositoriesWithContributedCommits
            totalRepositoriesWithContributedPullRequests
            restrictedContributionsCount

            commitContributionsByRepository(maxRepositories: 100) {
                repository {
                    id
                    owner {
                        login
                    }
                }
            }

            pullRequestContributionsByRepository(maxRepositories: 100) {
                repository {
                    id
                    owner {
                        login
                    }
                }
            }
        }
    }
}
"""

def load_github_token() -> str:
    token = os.getenv("PROFILE_GITHUB_TOKEN")

    if not token:
        raise RuntimeError("PROFILE_GITHUB_TOKEN is not set.")

    return token

def execute_query(
    query: str,
    variables: dict[str, Any],
    token: str,
) -> dict[str, Any]:
    response = requests.post(
        GITHUB_API_URL,
        headers={
            "Authorization": f"Bearer {token}",
        },
        json={
            "query": query,
            "variables": variables,
        },
        timeout=30,
    )

    response.raise_for_status()

    result = response.json()

    if result.get("errors"):
        raise RuntimeError(
            f"GitHub GraphQL errors: {result['errors']}"
        )

    return result["data"]

def fetch_user_stats(
    username: str,
    token: str,
) -> dict[str, Any]:
    cursor = None
    stars = 0

    while True:
        data = execute_query(
            USER_QUERY,
            {
                "username": username,
                "cursor": cursor,
            },
            token,
        )

        user = data["user"]

        if user is None:
            raise ValueError("GitHub user not found.")

        repositories = user["repositories"]

        stars += sum(
            repository["stargazerCount"]
            for repository in repositories["nodes"]
        )

        page_info = repositories["pageInfo"]

        if not page_info["hasNextPage"]:
            break

        cursor = page_info["endCursor"]

    return {
        "created_at": datetime.fromisoformat(user["createdAt"]),
        "public_repositories": repositories["totalCount"],
        "stars_received": stars,
    }

def fetch_activity(
    username: str,
    token: str,
    start: datetime,
    end: datetime,
) -> dict[str, Any]:
    data = execute_query(
        ACTIVITY_QUERY,
        {
            "username": username,
            "from": start.isoformat(),
            "to": end.isoformat(),
        },
        token,
    )

    user = data["user"]

    if user is None:
        raise ValueError("GitHub user not found.")

    collection = user["contributionsCollection"]

    commit_repositories = collection[
        "commitContributionsByRepository"
    ]

    pull_request_repositories = collection[
        "pullRequestContributionsByRepository"
    ]

    if (
        len(commit_repositories)
        < collection["totalRepositoriesWithContributedCommits"]
        or len(pull_request_repositories)
        < collection["totalRepositoriesWithContributedPullRequests"]
    ):
        raise RuntimeError("Contribution repository limit reached.")

    repositories = set()

    for contribution in (
        commit_repositories + pull_request_repositories
    ):
        repository = contribution["repository"]

        if repository["owner"]["login"].lower() != username.lower():
            repositories.add(repository["id"])

    return {
        "commits": collection["totalCommitContributions"],
        "pull_requests": collection["totalPullRequestContributions"],
        "restricted_contributions": collection["restrictedContributionsCount"],
        "repositories": repositories,
    }

def fetch_all_time_activity(
    username: str,
    token: str,
    created_at: datetime,
    end: datetime,
) -> dict[str, Any]:
    commits = 0
    pull_requests = 0
    restricted_contributions = 0
    repositories = set()

    start = created_at.astimezone(UTC).replace(
        hour=0, minute=0, second=0, microsecond=0
    )

    while start <= end:
        period_end = min(
            start + timedelta(days=365, seconds=-1),
            end,
        )

        activity = fetch_activity(
            username, token, start, period_end
        )

        commits += activity["commits"]
        pull_requests += activity["pull_requests"]
        restricted_contributions += activity["restricted_contributions"]
        repositories.update(activity["repositories"])

        start = period_end + timedelta(seconds=1)

    return {
        "commits": commits,
        "pull_requests": pull_requests,
        "restricted_contributions": restricted_contributions,
        "repositories": repositories,
    }

def get_github_stats(username: str) -> dict[str, Any]:
    token = load_github_token()

    user_stats = fetch_user_stats(username, token)

    end = datetime.now(UTC).replace(microsecond=0)
    start = end - timedelta(days=365)

    recent_activity = fetch_activity(
        username,
        token,
        start,
        end,
    )

    all_time_activity = fetch_all_time_activity(
        username,
        token,
        user_stats["created_at"],
        end,
    )

    for activity in (recent_activity, all_time_activity):
        activity["repositories_contributed_to"] = len(
            activity.pop("repositories")
        )

    return {
        "public_repositories": user_stats["public_repositories"],
        "stars_received": user_stats["stars_received"],
        "last_12_months": recent_activity,
        "all_time": all_time_activity,
    }