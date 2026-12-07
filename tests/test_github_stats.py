from datetime import datetime, UTC
from types import SimpleNamespace
from profile_generator import github_stats as stats
import pytest

def test_load_github_token(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("PROFILE_GITHUB_TOKEN", "test-token")

    assert stats.load_github_token() == "test-token"

def test_load_github_token_missing(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.delenv("PROFILE_GITHUB_TOKEN", raising=False)

    with pytest.raises(RuntimeError):
        stats.load_github_token()

def test_execute_query(monkeypatch: pytest.MonkeyPatch) -> None:
    response = SimpleNamespace(
        raise_for_status=lambda: None,
        json=lambda: {"data": {"user": {"login": "test-user"}}},
    )

    monkeypatch.setattr(
        stats.requests,
        "post",
        lambda *args, **kwargs: response,
    )

    result = stats.execute_query("query", {}, "test-token")

    assert result == {"user": {"login": "test-user"}}

def test_execute_query_graphql_error(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    response = SimpleNamespace(
        raise_for_status=lambda: None,
        json=lambda: {"errors": [{"message": "Invalid query"}]},
    )

    monkeypatch.setattr(
        stats.requests,
        "post",
        lambda *args, **kwargs: response,
    )

    with pytest.raises(RuntimeError):
        stats.execute_query("query", {}, "test-token")

def test_fetch_user_stats(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    pages = iter([
        {
            "user": {
                "createdAt": "2025-01-01T00:00:00Z",
                "repositories": {
                    "totalCount": 3,
                    "nodes": [
                        {"stargazerCount": 2},
                        {"stargazerCount": 3},
                    ],
                    "pageInfo": {
                        "hasNextPage": True,
                        "endCursor": "page-2",
                    },
                },
            },
        },
        {
            "user": {
                "createdAt": "2025-01-01T00:00:00Z",
                "repositories": {
                    "totalCount": 3,
                    "nodes": [
                        {"stargazerCount": 5},
                    ],
                    "pageInfo": {
                        "hasNextPage": False,
                        "endCursor": None,
                    },
                },
            },
        },
    ])

    monkeypatch.setattr(
        stats,
        "execute_query",
        lambda *args: next(pages),
    )

    result = stats.fetch_user_stats("test-user", "test-token")

    assert result == {
        "created_at": datetime(2025, 1, 1, tzinfo=UTC),
        "public_repositories": 3,
        "stars_received": 10,
    }

def test_fetch_activity(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    own_repository = {
        "repository": {
            "id": "repo-1",
            "owner": {"login": "test-user"},
        },
    }

    external_repository = {
        "repository": {
            "id": "repo-2",
            "owner": {"login": "another-user"},
        },
    }

    data = {
        "user": {
            "contributionsCollection": {
                "totalCommitContributions": 50,
                "totalPullRequestContributions": 10,
                "totalRepositoriesWithContributedCommits": 2,
                "totalRepositoriesWithContributedPullRequests": 1,
                "restrictedContributionsCount": 30,
                "commitContributionsByRepository": [
                    own_repository,
                    external_repository,
                ],
                "pullRequestContributionsByRepository": [
                    external_repository,
                ],
            },
        },
    }

    monkeypatch.setattr(
        stats,
        "execute_query",
        lambda *args: data,
    )

    result = stats.fetch_activity(
        "test-user",
        "test-token",
        datetime(2025, 1, 1, tzinfo=UTC),
        datetime(2025, 6, 1, tzinfo=UTC),
    )

    assert result == {
        "commits": 50,
        "pull_requests": 10,
        "restricted_contributions": 30,
        "repositories": {"repo-2"},
    }

def test_fetch_all_time_activity(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    activities = iter([
        {
            "commits": 100,
            "pull_requests": 10,
            "restricted_contributions": 40,
            "repositories": {"repo-1", "repo-2"},
        },
        {
            "commits": 50,
            "pull_requests": 5,
            "restricted_contributions": 20,
            "repositories": {"repo-2", "repo-3"},
        },
    ])

    monkeypatch.setattr(
        stats,
        "fetch_activity",
        lambda *args: next(activities),
    )

    result = stats.fetch_all_time_activity(
        "test-user",
        "test-token",
        datetime(2025, 1, 1, tzinfo=UTC),
        datetime(2026, 6, 1, tzinfo=UTC),
    )

    assert result == {
        "commits": 150,
        "pull_requests": 15,
        "restricted_contributions": 60,
        "repositories": {"repo-1", "repo-2", "repo-3"},
    }