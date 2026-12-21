"""Image handling for TrendScope: local showcase assets plus safe remote fetches."""

from functools import lru_cache
from io import BytesIO
from pathlib import Path

import requests
from PIL import Image, UnidentifiedImageError


MAX_PRODUCT_IMAGE_BYTES = 8 * 1024 * 1024
SHOWCASE_IMAGE_PATH = Path(__file__).parent / "assets" / "products" / "showcase_contact_sheet.webp"
SHOWCASE_COLUMNS = 5
SHOWCASE_ROWS = 2
SHOWCASE_TILE_BY_ITEM = {
    "Labubu": 0,
    "Pop It": 1,
    "Spinner": 2,
    "Sonny Angel": 3,
    "Hot Wheels": 4,
    "Beyblade X": 5,
    "NeeDoh Nice Cube": 6,
    "Tamagotchi": 7,
    "REDMI Buds 6 Play": 8,
    "Xiaomi Smart Band 10": 9,
}


@lru_cache(maxsize=1)
def _load_showcase_sheet() -> Image.Image | None:
    """Load the small local contact sheet once; never depend on remote image hosts."""
    try:
        with Image.open(SHOWCASE_IMAGE_PATH) as image:
            return image.convert("RGB")
    except (OSError, UnidentifiedImageError, ValueError):
        return None


def get_featured_image(item_name: str) -> Image.Image | None:
    """Return a separate local image crop for one of the ten showcase topics."""
    index = SHOWCASE_TILE_BY_ITEM.get(str(item_name or "").strip())
    if index is None:
        return None

    sheet = _load_showcase_sheet()
    if sheet is None:
        return None

    tile_width = sheet.width // SHOWCASE_COLUMNS
    tile_height = sheet.height // SHOWCASE_ROWS
    if (
        tile_width <= 0
        or tile_height <= 0
        or sheet.width % SHOWCASE_COLUMNS
        or sheet.height % SHOWCASE_ROWS
    ):
        return None

    column, row = index % SHOWCASE_COLUMNS, index // SHOWCASE_COLUMNS
    left, top = column * tile_width, row * tile_height
    return sheet.crop((left, top, left + tile_width, top + tile_height)).copy()


def download_product_image(url: str, referer: str | None = None) -> bytes | None:
    """Download and validate an optional remote image; return None on failure."""
    if not isinstance(url, str) or not url.startswith(("https://", "http://")):
        return None

    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/126.0.0.0 Safari/537.36"
        ),
        "Accept": "image/avif,image/webp,image/apng,image/*,*/*;q=0.8",
    }
    if isinstance(referer, str) and referer.startswith(("https://", "http://")):
        headers["Referer"] = referer

    try:
        response = requests.get(url, headers=headers, timeout=(4, 12))
        response.raise_for_status()
        image_bytes = response.content

        if not image_bytes or len(image_bytes) > MAX_PRODUCT_IMAGE_BYTES:
            return None

        with Image.open(BytesIO(image_bytes)) as image:
            image.verify()

        return image_bytes
    except (
        requests.RequestException,
        UnidentifiedImageError,
        OSError,
        ValueError,
    ):
        return None
