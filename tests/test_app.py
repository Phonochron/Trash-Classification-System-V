import io
import unittest

from PIL import Image

from app import app


class AppTests(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()

    def test_home_and_prediction(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"MobileNetV3", response.data)
        image = io.BytesIO()
        Image.new("RGB", (80, 100), "red").save(image, "PNG")
        image.seek(0)
        response = self.client.post("/", data={"image": (image, "image.png")})
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Model score (not calibrated)", response.data)
        self.assertIn(b"data:image/png;base64,", response.data)

    def test_invalid_inputs_and_size_limit(self):
        self.assertEqual(self.client.post("/", data={}).status_code, 400)
        for filename in ("image.jpg", "image.exe"):
            response = self.client.post("/", data={"image": (io.BytesIO(b"bad"), filename)})
            self.assertEqual(response.status_code, 400)
        response = self.client.post("/", data={
            "image": (io.BytesIO(b"x" * (4 * 1024 * 1024 + 1)), "large.jpg")
        })
        self.assertEqual(response.status_code, 413)


if __name__ == "__main__":
    unittest.main()
