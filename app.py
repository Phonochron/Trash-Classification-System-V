import base64
import io
from pathlib import Path

from flask import Flask, render_template, request
from PIL import Image, UnidentifiedImageError
from werkzeug.exceptions import RequestEntityTooLarge

from trash_classifier.inference import Predictor

ROOT = Path(__file__).resolve().parent
MODEL_PATH = ROOT / "stage4_results" / "mobilenet_v3_small.pt"
ALLOWED_EXTENSIONS = {"jpg", "jpeg", "png", "bmp", "webp"}
ALLOWED_FORMATS = {"JPEG", "PNG", "BMP", "WEBP"}
app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 4 * 1024 * 1024
predictor = Predictor(MODEL_PATH)


@app.errorhandler(RequestEntityTooLarge)
def too_large(error):
    return render_template("index.html", error="Ukuran file terlalu besar. Maksimal 4 MB."), 413


@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "GET":
        return render_template("index.html")

    file = request.files.get("image")
    if not file or not file.filename:
        return render_template("index.html", error="Silakan pilih gambar terlebih dahulu."), 400
    if "." not in file.filename or file.filename.rsplit(".", 1)[1].lower() not in ALLOWED_EXTENSIONS:
        return render_template("index.html", error="Format file tidak didukung."), 400

    content = file.read()
    try:
        with Image.open(io.BytesIO(content)) as image:
            if image.format not in ALLOWED_FORMATS:
                raise ValueError("Unsupported image format")
            image.load()
            predictions = predictor.predict(image)
            image_format = image.format
    except (UnidentifiedImageError, OSError, ValueError, Image.DecompressionBombError):
        return render_template("index.html", error="Gambar tidak valid atau tidak didukung."), 400

    top_predictions = [
        {"class_name": item["class_name"], "probability": round(item["score"] * 100, 2)}
        for item in predictions[:3]
    ]
    image_path = f"data:image/{image_format.lower()};base64,{base64.b64encode(content).decode('ascii')}"
    return render_template(
        "index.html", prediction=predictions[0]["class_name"],
        confidence=predictions[0]["score"] * 100, top_predictions=top_predictions,
        image_path=image_path,
        note="Skor model belum terkalibrasi. Objek di luar enam kelas tetap dapat menerima prediksi.",
    )


if __name__ == "__main__":
    app.run(debug=True)
