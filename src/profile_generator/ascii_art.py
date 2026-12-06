from pathlib import Path
from PIL import Image, ImageChops, ImageFilter, ImageFont

ASCII_CHARS = " -.:+=*xoO%#@"

def load_image(path: Path) -> Image.Image:
    return Image.open(path)

def to_grayscale(image: Image.Image) -> Image.Image:
    if "A" in image.getbands():
        with (
            image.convert("L") as grayscale,
            image.getchannel("A") as alpha,
        ):
            return ImageChops.multiply(grayscale, alpha)

    return image.convert("L")

def apply_gamma(
    image: Image.Image,
    gamma: float = 0.6,
) -> Image.Image:
    if gamma <= 0:
        raise ValueError("Gamma must be greater than zero.")

    return image.point(
        lambda pixel: round(255 * (pixel / 255) ** gamma)
    )

def resize_image(
    image: Image.Image,
    width: int = 60,
    correction_factor: float = 0.5,
) -> Image.Image:
    if width <= 0:
        raise ValueError("Width must be greater than zero.")

    if correction_factor <= 0:
        raise ValueError(
            "Correction factor must be greater than zero."
        )

    original_width, original_height = image.size

    height = max(
        1,
        round(
            original_height / original_width
            * width
            * correction_factor
        ),
    )

    return image.resize(
        (width, height),
        Image.Resampling.LANCZOS,
    )

def build_lookup_table(
    font_path: Path,
    characters: str = ASCII_CHARS,
    font_size: int = 64,
) -> tuple[str, ...]:
    if not characters:
        raise ValueError("Character set must not be empty.")

    font = ImageFont.truetype(
        str(font_path),
        size=font_size,
    )

    densities = {
        character: sum(font.getmask(character, mode="L"))
        for character in characters
    }

    max_density = max(densities.values())

    if max_density == 0:
        raise ValueError("Character density must not be zero.")

    normalized_densities = {
        character: density * 255 / max_density
        for character, density in densities.items()
    }

    return tuple(
        min(
            normalized_densities,
            key=lambda character: abs(
                normalized_densities[character] - pixel
            ),
        )
        for pixel in range(256)
    )

def pixel_to_ascii(
    pixel: int,
    lookup_table: tuple[str, ...],
) -> str:
    if not 0 <= pixel <= 255:
        raise ValueError("Pixel must be between 0 and 255.")

    return lookup_table[pixel]

def image_to_ascii(
    image: Image.Image,
    lookup_table: tuple[str, ...],
) -> str:
    if image.mode != "L":
        raise ValueError("Image must be in grayscale mode.")

    if len(lookup_table) != 256:
        raise ValueError(
            "Lookup table must contain 256 entries."
        )

    width, height = image.size

    lines = []

    for y in range(height):
        line = []

        for x in range(width):
            pixel = image.getpixel((x, y))
            character = pixel_to_ascii(pixel, lookup_table)

            line.append(character)

        lines.append("".join(line))

    return "\n".join(lines)

def convert_image_to_ascii(
    path: Path,
    font_path: Path,
    *,
    crop: tuple[int, int, int, int] | None = None,
    width: int = 60,
    correction_factor: float = 0.5,
    gamma: float = 0.6,
    blur_radius: float = 5,
    sharpen_radius: float = 1,
    sharpen_percent: int = 200,
    sharpen_threshold: int = 3,
) -> str:
    lookup_table = build_lookup_table(font_path)

    with (
        load_image(path) as image,
        image.crop(crop) if crop is not None else image.copy() as cropped,
        to_grayscale(cropped) as grayscale,
        grayscale.filter(
            ImageFilter.GaussianBlur(blur_radius)
        ) as blurred,
        apply_gamma(blurred, gamma) as corrected,
        resize_image(corrected, width, correction_factor) as resized,
        resized.filter(
            ImageFilter.UnsharpMask(
                radius=sharpen_radius,
                percent=sharpen_percent,
                threshold=sharpen_threshold,
            )
        ) as sharpened,
    ):
        return image_to_ascii(sharpened, lookup_table)