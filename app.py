from __future__ import annotations

import io
import base64
from typing import Tuple

from flask import Flask, render_template, request, jsonify
from PIL import Image
import numpy as np
from skimage.metrics import structural_similarity as ssim

app = Flask(__name__)

ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "webp", "bmp"}


def allowed_file(filename: str) -> bool:
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def load_image(file_storage) -> Image.Image:
    img = Image.open(file_storage.stream)
    # Ensure 3-channel RGB for consistency
    if img.mode not in ("RGB", "RGBA"):
        img = img.convert("RGB")
    if img.mode == "RGBA":
        # Drop alpha for SSIM comparison
        img = img.convert("RGB")
    return img


def prepare_images(img1: Image.Image, img2: Image.Image) -> Tuple[np.ndarray, np.ndarray]:
    # Resize second image to the first image size (keeping it simple for demo)
    size = img1.size
    if img2.size != size:
        img2 = img2.resize(size, Image.LANCZOS)

    # Convert to grayscale arrays for SSIM
    g1 = img1.convert("L")
    g2 = img2.convert("L")

    a1 = np.array(g1, dtype=np.float32)
    a2 = np.array(g2, dtype=np.float32)

    return a1, a2


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/compare", methods=["POST"])
def compare():
    if "image1" not in request.files or "image2" not in request.files:
        return jsonify({"error": "Both image1 and image2 files are required."}), 400

    f1 = request.files["image1"]
    f2 = request.files["image2"]

    if f1.filename == "" or f2.filename == "":
        return jsonify({"error": "Please choose two image files."}), 400

    if not (allowed_file(f1.filename) and allowed_file(f2.filename)):
        return jsonify({"error": "Unsupported file type. Use PNG, JPG, JPEG, WEBP, BMP."}), 400

    try:
        img1 = load_image(f1)
        img2 = load_image(f2)

        a1, a2 = prepare_images(img1, img2)
        score, diff = ssim(a1, a2, full=True, data_range=255)
        # Normalize diff to [0,255] for visualization
        diff_norm = (1 - diff)  # higher means more different
        diff_img = Image.fromarray(np.clip(diff_norm * 255.0, 0, 255).astype(np.uint8))

        # Encode diff image as PNG base64
        buf = io.BytesIO()
        diff_img.save(buf, format="PNG")
        b64_diff = base64.b64encode(buf.getvalue()).decode("ascii")

        return jsonify({
            "similarity": float(score),
            "similarity_percent": round(float(score) * 100.0, 2),
            "diff_png_base64": f"data:image/png;base64,{b64_diff}",
        })
    except Exception as e:
        return jsonify({"error": f"Failed to process images: {str(e)}"}), 500


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
