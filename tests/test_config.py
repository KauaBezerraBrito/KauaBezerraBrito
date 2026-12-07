from datetime import date
import pytest

from profile_generator.config import (
    load_profile,
    calculate_age,
    calculate_semester,
    load_birth_date,
)

def test_load_profile(tmp_path):
    path = tmp_path / "profile.json"

    path.write_text(
        '{"personal": {"name": "Test User"}}',
        encoding="utf-8",
    )

    profile = load_profile(path)

    assert profile == {"personal": {"name": "Test User"}}

def test_load_profile_invalid_structure(tmp_path):
    path = tmp_path / "profile.json"

    path.write_text("[]", encoding="utf-8")

    with pytest.raises(ValueError):
        load_profile(path)

@pytest.mark.parametrize(
    "today, expected",
    [
        (date(2026, 11, 22), 25),
        (date(2026, 11, 23), 26),
        (date(2026, 11, 24), 26),
    ],
)
def test_calculate_age(today, expected):
    birth_date = date(2000, 11, 23)

    assert calculate_age(birth_date, today) == expected

def test_calculate_age_future_birth_date():
    with pytest.raises(ValueError):
        calculate_age(
            date(2030, 1, 1),
            date(2026, 1, 1),
        )

@pytest.mark.parametrize(
    "start_year, start_semester, today, expected",
    [
        (2025, 1, date(2025, 1, 1), 1),
        (2025, 1, date(2026, 6, 30), 3),
        (2025, 1, date(2026, 7, 1), 4),
        (2025, 2, date(2026, 1, 1), 2),
    ],
)
def test_calculate_semester(
    start_year,
    start_semester,
    today,
    expected,
):
    assert calculate_semester(
        start_year,
        start_semester,
        today,
    ) == expected

def test_calculate_semester_invalid_start():
    with pytest.raises(ValueError):
        calculate_semester(2025, 3, date(2026, 1, 1))

def test_calculate_semester_before_enrollment():
    with pytest.raises(ValueError):
        calculate_semester(2025, 1, date(2024, 12, 31))

def test_load_birth_date(monkeypatch):
    monkeypatch.setenv("PROFILE_BIRTH_DATE", "2000-01-15")

    assert load_birth_date() == date(2000, 1, 15)

def test_load_birth_date_missing_variable(monkeypatch):
    monkeypatch.delenv("PROFILE_BIRTH_DATE", raising=False)

    with pytest.raises(RuntimeError):
        load_birth_date()

def test_load_birth_date_invalid_date(monkeypatch):
    monkeypatch.setenv("PROFILE_BIRTH_DATE", "invalid-date")

    with pytest.raises(ValueError):
        load_birth_date()