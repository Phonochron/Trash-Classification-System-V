import base64
import io
import re
import unittest

from PIL import Image

from app import app


class AppTests(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()

    def test_web_model_matches_training_model(self):
        import numpy as np
        from trash_classifier.data import preprocess_image as torch_preprocess
        from trash_classifier.inference import Predictor as TorchPredictor
        from trash_classifier.web_inference import Predictor as OnnxPredictor, preprocess_image

        torch_model = TorchPredictor("model_artifacts/mobilenet_v3_small.pt")
        onnx_model = OnnxPredictor("model_artifacts/mobilenet_v3_small.onnx")
        for size in ((80, 100), (101, 80), (224, 224)):
            image = Image.new("RGB", size, (17, 123, 211))
            np.testing.assert_allclose(preprocess_image(image)[0], torch_preprocess(image).numpy(), atol=1e-6)
            actual = {item["class_name"]: item["score"] for item in onnx_model.predict(image)}
            expected = {item["class_name"]: item["score"] for item in torch_model.predict(image)}
            for name in expected:
                self.assertAlmostEqual(actual[name], expected[name], delta=1e-5)

    def test_home_and_prediction(self):
        from app.index import app as vercel_app

        self.assertIs(vercel_app, app)
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Unggah foto", response.data)
        self.assertEqual(self.client.get("/static/style.css").status_code, 200)
        self.assertEqual(self.client.get("/static/script.js").status_code, 200)
        image = io.BytesIO()
        Image.new("RGB", (80, 100), "red").save(image, "PNG")
        image.seek(0)
        response = self.client.post("/", data={"image": (image, "image.png")})
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Skor model (belum terkalibrasi)", response.data)
        self.assertIn(b"data:image/jpeg;base64,", response.data)

    def test_large_upload_produces_bounded_response(self):
        import numpy as np

        pixels = np.random.default_rng(42).integers(
            0, 256, (900, 1200, 3), dtype=np.uint8
        )
        image = io.BytesIO()
        Image.fromarray(pixels).save(image, "PNG")
        self.assertGreater(image.tell(), 3 * 1024 * 1024)
        image.seek(0)
        response = self.client.post("/", data={"image": (image, "large.png")})
        self.assertEqual(response.status_code, 200)
        self.assertLess(len(response.data), 4 * 1024 * 1024)
        match = re.search(rb"data:image/jpeg;base64,([A-Za-z0-9+/=]+)", response.data)
        self.assertIsNotNone(match)
        with Image.open(io.BytesIO(base64.b64decode(match.group(1)))) as preview:
            self.assertLessEqual(max(preview.size), 768)

    def test_invalid_inputs_and_size_limit(self):
        self.assertEqual(self.client.post("/", data={}).status_code, 400)
        for filename in ("image.jpg", "image.exe"):
            response = self.client.post(
                "/", data={"image": (io.BytesIO(b"bad"), filename)}
            )
            self.assertEqual(response.status_code, 400)
        response = self.client.post(
            "/", data={"image": (io.BytesIO(b"x" * (4 * 1024 * 1024 + 1)), "large.jpg")}
        )
        self.assertEqual(response.status_code, 413)
        huge = io.BytesIO()
        Image.new("RGB", (5000, 4001), "white").save(huge, "PNG")
        huge.seek(0)
        response = self.client.post("/", data={"image": (huge, "huge.png")})
        self.assertEqual(response.status_code, 400)


if __name__ == "__main__":
    unittest.main()
