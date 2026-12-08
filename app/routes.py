"""Upload validation and classification results."""

import base64
import io

from flask import render_template, request
from PIL import Image, ImageOps, UnidentifiedImageError
from werkzeug.exceptions import RequestEntityTooLarge

from . import app, predictor

ALLOWED_EXTENSIONS = {"jpg", "jpeg", "png", "bmp", "webp"}
ALLOWED_FORMATS = {"JPEG", "PNG", "BMP", "WEBP"}
MAX_IMAGE_PIXELS = 20_000_000


@app.errorhandler(RequestEntityTooLarge)
def too_large(error):
    return render_template(
        "index.html", error="Ukuran file terlalu besar. Maksimal 4 MB."
    ), 413


@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "GET":
        return render_template("index.html")

    file = request.files.get("image")
    if not file or not file.filename:
        return render_template(
            "index.html", error="Silakan pilih gambar terlebih dahulu."
        ), 400
    if (
        "." not in file.filename
        or file.filename.rsplit(".", 1)[1].lower() not in ALLOWED_EXTENSIONS
    ):
        return render_template("index.html", error="Format file tidak didukung."), 400

    content = file.read()
    try:
        with Image.open(io.BytesIO(content)) as image:
            if (
                image.format not in ALLOWED_FORMATS
                or image.width * image.height > MAX_IMAGE_PIXELS
            ):
                raise ValueError("Unsupported image format or dimensions")
            image.load()
            predictions = predictor.predict(image)
            preview = ImageOps.exif_transpose(image).convert("RGB")
            preview.thumbnail((768, 768))
            preview_buffer = io.BytesIO()
            preview.save(preview_buffer, format="JPEG", quality=80)
            if preview_buffer.tell() > 1_000_000:
                raise ValueError("Preview exceeds size limit")
    except (
        UnidentifiedImageError,
        OSError,
        ValueError,
        Image.DecompressionBombError,
        Image.DecompressionBombWarning,
    ):
        return render_template(
            "index.html", error="Gambar tidak valid atau tidak didukung."
        ), 400

    top_predictions = [
        {"class_name": item["class_name"], "probability": round(item["score"] * 100, 2)}
        for item in predictions[:3]
    ]
    image_path = f"data:image/jpeg;base64,{base64.b64encode(preview_buffer.getvalue()).decode('ascii')}"
    return render_template(
        "index.html",
        prediction=predictions[0]["class_name"],
        confidence=predictions[0]["score"] * 100,
        top_predictions=top_predictions,
        image_path=image_path,
        note="Skor model belum terkalibrasi. Objek di luar enam kelas tetap dapat menerima prediksi.",
    )
