"""Тесты загрузки и проверки фотографий товаров."""

from io import BytesIO
import unittest
from unittest.mock import Mock, patch

import requests
from PIL import Image

from product_images import MAX_PRODUCT_IMAGE_BYTES, download_product_image


def make_png():
    buffer = BytesIO()
    Image.new("RGB", (2, 2), "white").save(buffer, format="PNG")
    return buffer.getvalue()


class ProductImageTests(unittest.TestCase):
    @patch("product_images.requests.get")
    def test_downloads_and_validates_image(self, mock_get):
        response = Mock()
        response.content = make_png()
        mock_get.return_value = response

        result = download_product_image(
            "https://images.example/product.png",
            referer="https://shop.example/product",
        )

        self.assertEqual(result, response.content)
        response.raise_for_status.assert_called_once_with()
        kwargs = mock_get.call_args.kwargs
        self.assertEqual(kwargs["timeout"], (4, 12))
        self.assertEqual(kwargs["headers"]["Referer"], "https://shop.example/product")
        self.assertIn("User-Agent", kwargs["headers"])

    @patch("product_images.requests.get")
    def test_rejects_html_error_page(self, mock_get):
        response = Mock()
        response.content = b"<html>Access denied</html>"
        mock_get.return_value = response

        self.assertIsNone(download_product_image("https://images.example/broken"))

    @patch("product_images.requests.get")
    def test_rejects_oversized_image(self, mock_get):
        response = Mock()
        response.content = b"x" * (MAX_PRODUCT_IMAGE_BYTES + 1)
        mock_get.return_value = response

        self.assertIsNone(download_product_image("https://images.example/large.png"))

    @patch("product_images.requests.get", side_effect=requests.ConnectionError("offline"))
    def test_returns_none_when_source_is_unavailable(self, _mock_get):
        self.assertIsNone(download_product_image("https://images.example/offline.png"))

    @patch("product_images.requests.get")
    def test_rejects_non_http_url(self, mock_get):
        self.assertIsNone(download_product_image("file:///etc/passwd"))
        mock_get.assert_not_called()


if __name__ == "__main__":
    unittest.main()



class FeaturedShowcaseImageTests(unittest.TestCase):
    def test_ten_showcase_items_have_distinct_local_images(self):
        self.assertEqual(len(SHOWCASE_TILE_BY_ITEM), 10)
        hashes = set()
        for item_name in SHOWCASE_TILE_BY_ITEM:
            image = get_featured_image(item_name)
            self.assertIsNotNone(image, item_name)
            self.assertEqual(image.size, (256, 256))
            hashes.add(image.tobytes())
        self.assertEqual(len(hashes), 10)
