"""Безопасная загрузка фотографий товаров с внешних источников."""

from io import BytesIO

import requests
from PIL import Image, UnidentifiedImageError


MAX_PRODUCT_IMAGE_BYTES = 8 * 1024 * 1024


def download_product_image(url: str, referer: str | None = None) -> bytes | None:
    """Скачивает и проверяет изображение на сервере; возвращает None при сбое."""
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
