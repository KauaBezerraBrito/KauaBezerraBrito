from xml.etree import ElementTree
from profile_generator.svg_renderer import (
    render_portrait,
    render_profile_svg,
    render_prompt,
    svg_text,
)

SVG_NS = {"svg": "http://www.w3.org/2000/svg"}

def test_svg_text():
    element = ElementTree.fromstring(
        svg_text(10, 20, "C++ & Python <3")
    )

    assert element.attrib["x"] == "10"
    assert element.attrib["y"] == "20"
    assert element.text == "C++ & Python <3"


def test_render_prompt():
    element = ElementTree.fromstring(
        render_prompt("user@github:~$", 36, "fastfetch")
    )

    characters = element.findall(
        ".//tspan[@class='command-char']"
    )

    assert element.text == "user@github:~$"
    assert len(characters) == len("fastfetch")

    assert "".join(
        character.text for character in characters
    ) == "fastfetch"


def test_render_final_prompt():
    element = ElementTree.fromstring(
        render_prompt("user@github:~$", 700)
    )

    cursor = element.find("tspan[@id='cursor']")

    assert cursor is not None
    assert cursor.text.strip() == "█"


def test_render_portrait():
    elements = render_portrait(
        "A B\n C ",
        x=10,
        y=20,
    )

    characters = [
        ElementTree.fromstring(element).text
        for element in elements
    ]

    assert characters == ["A", "B", "C"]


def test_render_profile_svg():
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

    svg = render_profile_svg(
        profile=profile,
        stats=stats,
        portrait="ABC\nDEF",
        age=20,
        semester=4,
    )

    root = ElementTree.fromstring(svg)

    assert root.tag == f"{{{SVG_NS['svg']}}}svg"

    assert root.find(
        ".//svg:g[@id='terminal-output']",
        SVG_NS,
    ) is not None

    assert root.find(
        ".//svg:g[@id='final-prompt']",
        SVG_NS,
    ) is not None

    texts = [
        element.text
        for element in root.findall(".//svg:text", SVG_NS)
    ]

    for expected in (
        "Personal",
        "Education",
        "System",
        "GitHub",
        "Test User",
        "20 years",
        "Computer Science",
        "Python",
        "100",
        "Restricted contributions",
        "Last 12 months",
        "All time",
    ):
        assert expected in texts

    style = root.find("svg:style", SVG_NS)

    assert style is not None
    assert "prefers-reduced-motion" in style.text
    assert "@keyframes blink" in style.text
    assert "infinite" in style.text