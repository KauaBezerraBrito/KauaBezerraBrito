from pathlib import Path

import pytest
from PIL import Image, ImageFont

from profile_generator.ascii_art import (
    ASCII_CHARS,
    apply_gamma,
    build_lookup_table,
    convert_image_to_ascii,
    image_to_ascii,
    load_image,
    pixel_to_ascii,
    resize_image,
    to_grayscale,
)


@pytest.fixture
def font_path(monkeypatch: pytest.MonkeyPatch) -> Path:
    font = ImageFont.load_default(size=64)

    monkeypatch.setattr(
        ImageFont,
        "truetype",
        lambda *args, **kwargs: font,
    )

    return Path("test-font.ttf")


def test_load_image(tmp_path: Path) -> None:
    image_path = tmp_path / "test.png"

    with Image.new("RGB", (10, 20)) as image:
        image.save(image_path)

    with load_image(image_path) as loaded:
        assert loaded.format == "PNG"
        assert loaded.size == (10, 20)
        assert loaded.mode == "RGB"


def test_to_grayscale_rgb() -> None:
    with Image.new("RGB", (10, 20), (100, 100, 100)) as image:
        with to_grayscale(image) as grayscale:
            assert grayscale.mode == "L"
            assert grayscale.size == (10, 20)
            assert grayscale.getpixel((0, 0)) == 100


@pytest.mark.parametrize(
    "alpha, expected",
    [
        (0, 0),
        (128, 100),
        (255, 200),
    ],
)
def test_to_grayscale_rgba(
    alpha: int,
    expected: int,
) -> None:
    with Image.new(
        "RGBA",
        (1, 1),
        (200, 200, 200, alpha),
    ) as image:
        with to_grayscale(image) as grayscale:
            assert grayscale.mode == "L"
            assert grayscale.getpixel((0, 0)) == expected


def test_apply_gamma() -> None:
    with Image.new("L", (5, 1)) as image:
        image.putdata([0, 64, 128, 192, 255])

        with apply_gamma(image, gamma=0.6) as corrected:
            assert list(corrected.get_flattened_data()) == [
                0, 111, 169, 215, 255
            ]


@pytest.mark.parametrize("gamma", [0, -1])
def test_apply_gamma_invalid_gamma(gamma: float) -> None:
    with Image.new("L", (1, 1)) as image:
        with pytest.raises(ValueError):
            apply_gamma(image, gamma=gamma)


def test_resize_image() -> None:
    with Image.new("L", (120, 80)) as image:
        with resize_image(image, width=60) as resized:
            assert resized.size == (60, 20)
            assert resized.mode == "L"


def test_resize_image_minimum_height() -> None:
    with Image.new("L", (1000, 1)) as image:
        with resize_image(image, width=10) as resized:
            assert resized.size == (10, 1)


@pytest.mark.parametrize(
    "width, correction_factor",
    [
        (0, 0.5),
        (-1, 0.5),
        (60, 0),
        (60, -1),
    ],
)
def test_resize_image_invalid_parameters(
    width: int,
    correction_factor: float,
) -> None:
    with Image.new("L", (10, 10)) as image:
        with pytest.raises(ValueError):
            resize_image(
                image,
                width=width,
                correction_factor=correction_factor,
            )


def test_build_lookup_table(font_path: Path) -> None:
    lookup_table = build_lookup_table(
        font_path,
        characters=" @",
    )

    assert isinstance(lookup_table, tuple)
    assert len(lookup_table) == 256
    assert lookup_table[0] == " "
    assert lookup_table[127] == " "
    assert lookup_table[128] == "@"
    assert lookup_table[255] == "@"


def test_pixel_to_ascii() -> None:
    lookup_table = tuple(" " * 128 + "@" * 128)

    assert pixel_to_ascii(0, lookup_table) == " "
    assert pixel_to_ascii(127, lookup_table) == " "
    assert pixel_to_ascii(128, lookup_table) == "@"
    assert pixel_to_ascii(255, lookup_table) == "@"


def test_image_to_ascii() -> None:
    lookup_table = tuple(" " * 128 + "@" * 128)

    with Image.new("L", (2, 2)) as image:
        image.putdata([0, 255, 255, 0])

        assert image_to_ascii(image, lookup_table) == " @\n@ "


def test_convert_image_to_ascii(
    tmp_path: Path,
    font_path: Path,
) -> None:
    image_path = tmp_path / "test.png"

    with Image.new(
        "RGBA",
        (80, 40),
        (255, 255, 255, 0),
    ) as image:
        image.paste((255, 255, 255, 255), (40, 0, 80, 40))
        image.save(image_path)

    result = convert_image_to_ascii(
        image_path,
        font_path,
        crop=(8, 0, 72, 40),
        width=32,
    )

    lines = result.splitlines()
    lookup_table = build_lookup_table(font_path)

    assert len(lines) == 10
    assert all(len(line) == 32 for line in lines)
    assert all(line[0] == " " for line in lines)
    assert all(line[-1] == lookup_table[255] for line in lines)
    assert set(result.replace("\n", "")) <= set(ASCII_CHARS)