"""Flask application and MobileNet model initialization."""

from pathlib import Path

from flask import Flask

from trash_classifier.web_inference import Predictor

ROOT = Path(__file__).resolve().parent.parent
app = Flask(
    __name__, static_folder=str(ROOT / "public" / "static"), static_url_path="/static"
)
app.config["MAX_CONTENT_LENGTH"] = 4 * 1024 * 1024
predictor = Predictor(ROOT / "model_artifacts" / "mobilenet_v3_small.onnx")

from . import routes  # noqa: E402,F401
