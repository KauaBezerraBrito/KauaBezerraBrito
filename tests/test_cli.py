from pathlib import Path
from xml.etree import ElementTree
from profile_generator import cli
import pytest
import json

def test_generate_profile(tmp_path, monkeypatch):
    profile = {
        "personal": {
            "name": "Test User",
            "interests": ["Cybersecurity"],
            "spoken_languages": {
                "English": "Intermediate",
            },
        },
        "education": {
            "institution": "University",
            "degree": "Computer Science",
            "start_year": 2025,
            "start_semester": 1,
        },
        "technical": {
            "operating_systems": ["Linux"],
            "programming_languages": ["Python"],
            "frameworks": ["FastAPI"],
            "databases": ["PostgreSQL"],
            "tools": ["Git"],
            "currently_learning": ["Networking"],
        },
        "github": {
            "username": "test-user",
        },
        "contact": {
            "email": "test@example.com",
            "linkedin": "https://www.linkedin.com/in/test-user/",
        },
    }

    stats = {
        "public_repositories": 5,
        "stars_received": 10,
        "last_12_months": {
            "commits": 50,
            "pull_requests": 8,
            "restricted_contributions": 20,
            "repositories_contributed_to": 3,
        },
        "all_time": {
            "commits": 100,
            "pull_requests": 15,
            "restricted_contributions": 40,
            "repositories_contributed_to": 6,
        },
    }

    profile_path = tmp_path / "profile.json"
    portrait_path = tmp_path / "portrait.txt"
    output_path = tmp_path / "assets" / "profile.svg"

    profile_path.write_text(
        json.dumps(profile),
        encoding="utf-8",
    )

    portrait_path.write_text(
        "ABC\nDEF",
        encoding="utf-8",
    )

    monkeypatch.setenv(
        "PROFILE_BIRTH_DATE",
        "2000-11-23",
    )

    def fake_get_github_stats(username):
        assert username == "test-user"
        return stats

    monkeypatch.setattr(
        cli,
        "get_github_stats",
        fake_get_github_stats,
    )

    cli.generate_profile(
        profile_path,
        portrait_path,
        output_path,
    )

    assert output_path.exists()

    root = ElementTree.parse(output_path).getroot()

    assert root.tag == "{http://www.w3.org/2000/svg}svg"

    svg = output_path.read_text(encoding="utf-8")

    assert "Test User" in svg
    assert "test-user@github" in svg
    assert "Computer Science" in svg


@pytest.mark.parametrize(
    "argv, expected",
    [
        (
            [],
            (
                Path("config/profile.json"),
                Path("assets/portrait.txt"),
                Path("assets/profile.svg"),
            ),
        ),
        (
            [
                "--profile", "custom.json",
                "--portrait", "custom.txt",
                "--output", "custom.svg",
            ],
            (
                Path("custom.json"),
                Path("custom.txt"),
                Path("custom.svg"),
            ),
        ),
    ],
)
def test_main(argv, expected, monkeypatch, capsys):
    received = []

    def fake_generate_profile(
        profile_path,
        portrait_path,
        output_path,
    ):
        received.extend(
            (profile_path, portrait_path, output_path)
        )

    monkeypatch.setattr(
        cli,
        "generate_profile",
        fake_generate_profile,
    )

    cli.main(argv)

    assert tuple(received) == expected

    assert "Profile generated successfully" in (
        capsys.readouterr().out
    )