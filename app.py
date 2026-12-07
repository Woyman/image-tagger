import csv
import io
import os
import sys
import time
from pathlib import Path

import numpy as np
import onnxruntime as ort
from flask import Flask, jsonify, render_template, request
from huggingface_hub import hf_hub_download
from PIL import Image

REPO_ID = "SmilingWolf/wd-convnext-tagger-v3"
BASE_DIR = Path(__file__).resolve().parent
MODELS_DIR = BASE_DIR / "models" / "wd-convnext-tagger-v3"

KAOMOJI = {
    "0_0", "(o)_(o)", "+_+", "+_-", "._.", "<o>_<o>", "<|>_<|>", "=_=", ">_<",
    "3_3", "6_9", ">_o", "@_@", "^_^", "o_o", "u_u", "x_x", "|_|", "||_||",
}

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 30 * 1024 * 1024  # 30 MB max upload

_session = None
_input_name = None
_output_name = None
_target_size = 448
_tags = []  # list of (name, category)


def ensure_model():
    MODELS_DIR.mkdir(parents=True, exist_ok=True)
    model_path = hf_hub_download(
        repo_id=REPO_ID,
        filename="model.onnx",
        local_dir=str(MODELS_DIR),
    )
    tags_path = hf_hub_download(
        repo_id=REPO_ID,
        filename="selected_tags.csv",
        local_dir=str(MODELS_DIR),
    )
    return Path(model_path), Path(tags_path)


def load_model():
    global _session, _input_name, _output_name, _target_size, _tags
    if _session is not None:
        return

    model_path, tags_path = ensure_model()

    _tags = []
    with open(tags_path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            _tags.append((row["name"], int(row["category"])))

    opts = ort.SessionOptions()
    opts.graph_optimization_level = ort.GraphOptimizationLevel.ORT_ENABLE_ALL
    _session = ort.InferenceSession(
        str(model_path),
        sess_options=opts,
        providers=["CPUExecutionProvider"],
    )
    inp = _session.get_inputs()[0]
    _input_name = inp.name
    _target_size = int(inp.shape[1]) if len(inp.shape) >= 2 and isinstance(inp.shape[1], int) else 448
    _output_name = _session.get_outputs()[0].name


def preprocess_image(image: Image.Image, target_size: int) -> np.ndarray:
    # Composite transparency onto pure white background
    if image.mode in ("RGBA", "LA") or (image.mode == "P" and "transparency" in image.info):
        rgba = image.convert("RGBA")
        canvas = Image.new("RGBA", rgba.size, (255, 255, 255, 255))
        canvas.alpha_composite(rgba)
        rgb = canvas.convert("RGB")
    else:
        rgb = image.convert("RGB")

    # Pad to square with white
    w, h = rgb.size
    max_dim = max(w, h)
    padded = Image.new("RGB", (max_dim, max_dim), (255, 255, 255))
    padded.paste(rgb, ((max_dim - w) // 2, (max_dim - h) // 2))

    # Bicubic resize to model input size
    if max_dim != target_size:
        padded = padded.resize((target_size, target_size), Image.Resampling.BICUBIC)

    # Convert RGB -> BGR float32 (0..255, SmilingWolf WD14 convention)
    arr = np.asarray(padded, dtype=np.float32)
    arr = arr[:, :, ::-1]
    return np.expand_dims(arr, axis=0)


def run_inference(image: Image.Image, min_floor: float = 0.15):
    load_model()
    t0 = time.perf_counter()
    inp = preprocess_image(image, _target_size)
    probs = _session.run([_output_name], {_input_name: inp})[0][0]
    elapsed_ms = round((time.perf_counter() - t0) * 1000, 1)

    ratings = []
    characters = []
    generals = []

    for (name, cat), score in zip(_tags, probs):
        s = float(score)
        if cat == 9:
            ratings.append({"tag": name, "score": round(s, 4)})
        elif cat == 4 and s >= min_floor:
            characters.append({"tag": name, "score": round(s, 4)})
        elif cat == 0 and s >= min_floor:
            generals.append({"tag": name, "score": round(s, 4)})

    ratings.sort(key=lambda x: x["score"], reverse=True)
    characters.sort(key=lambda x: x["score"], reverse=True)
    generals.sort(key=lambda x: x["score"], reverse=True)

    return {
        "model": REPO_ID,
        "elapsed_ms": elapsed_ms,
        "ratings": ratings,
        "characters": characters,
        "generals": generals,
        "kaomoji": sorted(KAOMOJI),
    }


@app.route("/")
def index():
    return render_template("index.html", model_name=REPO_ID)


@app.route("/api/health")
def health():
    return jsonify({"status": "ok", "model": REPO_ID, "loaded": _session is not None})


@app.route("/api/tag", methods=["POST"])
def api_tag():
    if "image" not in request.files:
        return jsonify({"error": "File gambar tidak ditemukan."}), 400
    f = request.files["image"]
    if not f.filename and f.content_length == 0:
        return jsonify({"error": "File kosong."}), 400
    try:
        raw = f.read()
        img = Image.open(io.BytesIO(raw))
        img.load()
    except Exception as e:
        return jsonify({"error": f"Gagal membaca gambar: {e}"}), 400

    try:
        result = run_inference(img, min_floor=0.15)
        return jsonify(result)
    except Exception as e:
        return jsonify({"error": f"Gagal menjalankan tagger: {e}"}), 500


if __name__ == "__main__":
    if "--download-only" in sys.argv:
        print(f"Downloading {REPO_ID} into {MODELS_DIR} ...")
        m, t = ensure_model()
        print(f"Ready: {m} and {t}")
        sys.exit(0)

    port = int(os.environ.get("PORT", "7860"))
    print(f"Loading model {REPO_ID} ...")
    load_model()
    print(f"WD14 Tagger siap di http://127.0.0.1:{port}")
    app.run(host="127.0.0.1", port=port, debug=False)
