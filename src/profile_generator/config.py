from datetime import date
from pathlib import Path
from typing import Any
import json
import os

def load_profile(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as file:
        profile = json.load(file)

    if not isinstance(profile, dict):
        raise ValueError(
            "Profile configuration must be a JSON object."
        )

    return profile

def calculate_age(
    birth_date: date,
    today: date | None = None,
) -> int:
    if today is None:
        today = date.today()

    if birth_date > today:
        raise ValueError("Birth date cannot be in the future.")

    age = today.year - birth_date.year

    if (today.month, today.day) < (
        birth_date.month, birth_date.day
    ):
        age -= 1

    return age

def calculate_semester(
    start_year: int,
    start_semester: int,
    today: date | None = None,
) -> int:
    if today is None:
        today = date.today()

    if start_semester not in (1, 2):
        raise ValueError("Start semester must be 1 or 2.")

    current_semester = 1 if today.month <= 6 else 2

    semester = (
        (today.year - start_year) * 2
        + current_semester
        - start_semester
        + 1
    )

    if semester < 1:
        raise ValueError("Academic enrollment has not started.")

    return semester

def load_birth_date() -> date:
    value = os.getenv("PROFILE_BIRTH_DATE")

    if not value:
        raise RuntimeError("PROFILE_BIRTH_DATE is not set.")

    try:
        return date.fromisoformat(value)
    except ValueError:
        raise ValueError(
            "PROFILE_BIRTH_DATE must be a valid date (YYYY-MM-DD)."
        ) from None