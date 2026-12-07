from xml.sax.saxutils import escape
from typing import Any

WIDTH = 1120
PADDING = 28

BACKGROUND = "#090909"
ACCENT_COLOR = "#EF4444"
TEXT_COLOR = "#E6E6E6"
PORTRAIT_COLOR = "#FFFFFF"
COMMAND_COLOR = "#FFFFFF"

FONT_FAMILY = "Ubuntu Mono, DejaVu Sans Mono, monospace"

SECTION_X = 475
SECTION_WIDTH = WIDTH - SECTION_X - PADDING
ROW_HEIGHT = 21
SECTION_GAP = 32

PORTRAIT_WIDTH = 420
PORTRAIT_FONT_SIZE = 12
PORTRAIT_LINE_HEIGHT = 14

ANIMATION_STYLES = """
<style>
    @media (prefers-reduced-motion: no-preference) {
        .command-char {
            animation: type-character 1ms step-end both;
        }

        #terminal-output {
            animation: reveal 120ms ease-out 1.05s both;
        }

        #final-prompt {
            animation: reveal 1ms step-end 1.25s both;
        }

        #cursor {
            animation: blink 1s step-end 1.35s infinite;
        }

        @keyframes type-character {
            from { fill-opacity: 0; }
            to { fill-opacity: 1; }
        }

        @keyframes reveal {
            from { opacity: 0; }
            to { opacity: 1; }
        }

        @keyframes blink {
            0%, 100% { fill-opacity: 1; }
            50% { fill-opacity: 0; }
        }
    }
</style>
"""

def svg_text(
    x: float,
    y: float,
    value: str | int,
    color: str = TEXT_COLOR,
    size: int = 16,
) -> str:
    return (
        f'<text x="{x}" y="{y}" '
        f'fill="{color}" font-size="{size}">'
        f'{escape(str(value))}</text>'
    )

def render_prompt(
    prompt: str,
    y: int,
    command: str | None = None,
) -> str:
    if command is not None:
        characters = []

        for index, character in enumerate(command):
            delay = 0.15 + index * 0.09

            characters.append(
                f'<tspan class="command-char" '
                f'style="animation-delay: {delay:.2f}s">'
                f'{escape(character)}</tspan>'
            )

        suffix = (
            f'<tspan fill="{COMMAND_COLOR}">'
            f' {"".join(characters)}</tspan>'
        )

    else:
        suffix = (
            f'<tspan id="cursor" fill="{COMMAND_COLOR}">'
            ' █</tspan>'
        )

    return (
        f'<text x="{PADDING}" y="{y}" '
        f'fill="{ACCENT_COLOR}" font-size="18" '
        f'xml:space="preserve">'
        f'{escape(prompt)}{suffix}'
        '</text>'
    )

def render_portrait(
    portrait: str,
    x: int,
    y: int,
) -> list[str]:
    lines = portrait.splitlines()

    columns = max(map(len, lines), default=0)

    if columns == 0:
        return []

    character_width = PORTRAIT_WIDTH / columns

    elements = []

    for row, line in enumerate(lines):
        for column, character in enumerate(line):
            if character == " ":
                continue

            character_x = round(
                x + column * character_width,
                2,
            )

            character_y = y + row * PORTRAIT_LINE_HEIGHT

            elements.append(
                svg_text(
                    character_x,
                    character_y,
                    character,
                    PORTRAIT_COLOR,
                    PORTRAIT_FONT_SIZE,
                )
            )

    return elements

def render_section(
    title: str,
    rows: list[tuple[str, ...]],
    y: int,
    columns: tuple[int, ...] = (0, 158),
) -> tuple[list[str], int]:
    x = SECTION_X
    right = x + SECTION_WIDTH
    bottom = y + 22 + len(rows) * ROW_HEIGHT

    center = x + SECTION_WIDTH / 2
    title_gap = (len(title) * 11 + 16) / 2

    corner_height = 10

    elements = [
        (
            f'<path d="'
            f'M {x} {y + corner_height} '
            f'V {y} H {center - title_gap} '
            f'M {center + title_gap} {y} '
            f'H {right} V {y + corner_height} '
            f'M {x} {bottom - corner_height} '
            f'V {bottom} H {right} '
            f'V {bottom - corner_height}" '
            f'fill="none" stroke="{ACCENT_COLOR}" '
            f'stroke-width="1.5"/>'
        ),
        (
            f'<text x="{center}" y="{y + 5}" '
            f'fill="{ACCENT_COLOR}" font-size="17" '
            f'text-anchor="middle">'
            f'{escape(title)}</text>'
        ),
    ]

    for index, row in enumerate(rows):
        row_y = y + 29 + index * ROW_HEIGHT

        for column, value in zip(columns, row):
            elements.append(
                svg_text(
                    x + 18 + column,
                    row_y,
                    value,
                    ACCENT_COLOR if column == 0 else TEXT_COLOR,
                )
            )

    return elements, bottom + SECTION_GAP

def render_profile_svg(
    profile: dict[str, Any],
    stats: dict[str, Any],
    portrait: str,
    age: int,
    semester: int,
) -> str:
    personal = profile["personal"]
    education = profile["education"]
    technical = profile["technical"]
    username = profile["github"]["username"]

    recent = stats["last_12_months"]
    all_time = stats["all_time"]

    personal_rows = [
        ("Name", personal["name"]),
        ("Age", f"{age} years"),
        ("Interests", ", ".join(personal["interests"])),
        (
            "Languages",
            ", ".join(
                f"{language} ({level})"
                for language, level
                in personal["spoken_languages"].items()
            ),
        ),
    ]

    education_rows = [
        ("Institution", education["institution"]),
        ("Degree", education["degree"]),
        ("Semester", str(semester)),
    ]

    technical_rows = [
        (
            "OS",
            ", ".join(technical["operating_systems"]),
        ),
        (
            "Languages",
            ", ".join(technical["programming_languages"]),
        ),
        (
            "Frameworks",
            ", ".join(technical["frameworks"]),
        ),
        (
            "Databases",
            ", ".join(technical["databases"]),
        ),
        (
            "Tools",
            ", ".join(technical["tools"]),
        ),
        (
            "Learning",
            ", ".join(technical["currently_learning"]),
        ),
    ]

    github_rows = [
        (
            "Public repos",
            str(stats["public_repositories"]),
        ),
        (
            "Stars received",
            str(stats["stars_received"]),
        ),
        (
            "",
            "Last 12 months",
            "All time",
        ),
        (
            "Commits",
            str(recent["commits"]),
            str(all_time["commits"]),
        ),
        (
            "Pull requests",
            str(recent["pull_requests"]),
            str(all_time["pull_requests"]),
        ),
        (
            "Restricted contributions",
            str(recent["restricted_contributions"]),
            str(all_time["restricted_contributions"]),
        ),
        (
            "Repos contributed to",
            str(recent["repositories_contributed_to"]),
            str(all_time["repositories_contributed_to"]),
        ),
    ]

    prompt = f"{username}@github:~$"

    header = render_prompt(prompt, 36, command="fastfetch")

    elements = []

    section_top = 65
    y = section_top

    sections = [
        ("Personal", personal_rows),
        ("Education", education_rows),
        ("System", technical_rows),
        ("GitHub", github_rows),
    ]

    for title, rows in sections:
        columns = (
            (0, 280, 420)
            if title == "GitHub"
            else (0, 158)
        )

        section, y = render_section(
            title,
            rows,
            y,
            columns,
        )

        elements.extend(section)

    section_bottom = y - SECTION_GAP
    sections_height = section_bottom - section_top

    portrait_lines = portrait.splitlines()

    while portrait_lines and not portrait_lines[0].strip():
        portrait_lines.pop(0)

    while portrait_lines and not portrait_lines[-1].strip():
        portrait_lines.pop()

    portrait_height = (
        len(portrait_lines) * PORTRAIT_LINE_HEIGHT
    )

    portrait_y = (
        section_top
        + (sections_height - portrait_height) // 2
        + PORTRAIT_FONT_SIZE
    )

    elements.extend(
        render_portrait(
            "\n".join(portrait_lines),
            PADDING,
            portrait_y,
        )
    )

    portrait_bottom = (
        portrait_y - PORTRAIT_FONT_SIZE + portrait_height
    )

    footer_y = max(
        y,
        portrait_bottom + SECTION_GAP,
    ) + 10

    height = footer_y + PADDING

    footer = render_prompt(prompt, footer_y)

    content = "\n".join(elements)

    return f"""<svg xmlns="http://www.w3.org/2000/svg"
    width="{WIDTH}"
    height="{height}"
    viewBox="0 0 {WIDTH} {height}"
    role="img">
    <title>{escape(personal["name"])} - GitHub Profile</title>

    {ANIMATION_STYLES}

    <rect width="100%" height="100%" rx="10" fill="{BACKGROUND}"/>

    <g font-family="{FONT_FAMILY}">
        {header}

        <g id="terminal-output">
            {content}
        </g>

        <g id="final-prompt">
            {footer}
        </g>
    </g>
</svg>
"""