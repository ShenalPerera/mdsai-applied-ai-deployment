"""SageMaker's authenticated endpoint invokes this private container server."""
import json
from pathlib import Path

from flask import Flask, request, jsonify
from PIL import UnidentifiedImageError
from werkzeug.exceptions import RequestEntityTooLarge

from .contract import SCORE_THRESHOLD
from .model import load_model, predict_batch
from .preprocessing import MAX_IMAGE_BYTES, decode_image

config = json.loads(Path("/opt/program/config/release.json").read_text())
checkpoint_hash = config["model"]["checkpoint_sha256"]
model = load_model(Path("/opt/ml/model/best.pt"), checkpoint_hash)
app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = MAX_IMAGE_BYTES


@app.route("/ping", methods=["GET", "POST"])
def ping():
    return "", 200


@app.errorhandler(RequestEntityTooLarge)
def too_large(_):
    return jsonify(error="Image exceeds request size limit"), 413


@app.post("/invocations")
def invoke():
    if request.mimetype not in ("image/jpeg", "image/png"):
        return jsonify(error="Expected image/jpeg or image/png"), 415
    try:
        img = decode_image(request.get_data(cache=False))
    except (ValueError, OSError, UnidentifiedImageError):
        return jsonify(error="Invalid image"), 400
    scores = predict_batch(model, [img])[0]
    return jsonify(schema_version=1, checkpoint_sha256=checkpoint_hash,
                   scores=scores, retake=scores["UNREC"] >= SCORE_THRESHOLD)
