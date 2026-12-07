from pathlib import Path
import argparse
from profile_generator.config import (
    calculate_age,
    calculate_semester,
    load_birth_date,
    load_profile,
)
from profile_generator.github_stats import get_github_stats
from profile_generator.svg_renderer import render_profile_svg

def generate_profile(
    profile_path: Path,
    portrait_path: Path,
    output_path: Path,
) -> None:
    profile = load_profile(profile_path)

    portrait = portrait_path.read_text(encoding="utf-8")

    age = calculate_age(load_birth_date())

    education = profile["education"]

    semester = calculate_semester(
        education["start_year"],
        education["start_semester"],
    )

    stats = get_github_stats(
        profile["github"]["username"]
    )

    svg = render_profile_svg(
        profile=profile,
        stats=stats,
        portrait=portrait,
        age=age,
        semester=semester,
    )

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    output_path.write_text(svg, encoding="utf-8")

def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(
        description="Generate a Fastfetch-inspired GitHub profile.",
    )

    parser.add_argument(
        "--profile",
        type=Path,
        default=Path("config/profile.json"),
        help="Path to the profile configuration.",
    )

    parser.add_argument(
        "--portrait",
        type=Path,
        default=Path("assets/portrait.txt"),
        help="Path to the ASCII portrait.",
    )

    parser.add_argument(
        "--output",
        type=Path,
        default=Path("assets/profile.svg"),
        help="Path to the generated SVG.",
    )

    args = parser.parse_args(argv)

    generate_profile(
        profile_path=args.profile,
        portrait_path=args.portrait,
        output_path=args.output,
    )

    print(f"Profile generated successfully: {args.output}")