"""Prepare images without changing raw orientation.

Derived from the student's capstone src/data/cache.py and
src/features/classical.py at e407c2c14b384bc1f8fc1cd091a32387883f3633.
"""
from io import BytesIO

from PIL import Image

IMAGE_SIZE = 224
PAD_RGB = (124, 116, 104)
MAX_IMAGE_BYTES = 10 * 1024 * 1024
MAX_IMAGE_PIXELS = 25_000_000
ALLOWED_FORMATS = {"JPEG", "PNG"}


def decode_image(payload: bytes) -> Image.Image:
    """Accept single-frame JPEG/PNG; strip metadata, never auto-rotate."""
    if not isinstance(payload, bytes) or not 0 < len(payload) <= MAX_IMAGE_BYTES:
        raise ValueError("Invalid image size")
    with Image.open(BytesIO(payload)) as image:
        if image.format not in ALLOWED_FORMATS or getattr(image, "n_frames", 1) != 1:
            raise ValueError("Expected a single JPEG or PNG image")
        if image.width * image.height > MAX_IMAGE_PIXELS:
            raise ValueError("Image dimensions exceed policy")
        rgb = image.convert("RGB")
        clean = Image.new("RGB", rgb.size)
        clean.paste(rgb)
        return clean


def letterbox(image: Image.Image) -> Image.Image:
    """Replicate capstone LANCZOS resize + mean-colour letterboxing."""
    scale = IMAGE_SIZE / max(image.size)
    size = (max(1, round(image.width * scale)), max(1, round(image.height * scale)))
    content = image.resize(size, Image.Resampling.LANCZOS)
    canvas = Image.new("RGB", (IMAGE_SIZE, IMAGE_SIZE), PAD_RGB)
    canvas.paste(content, ((IMAGE_SIZE - content.width) // 2, (IMAGE_SIZE - content.height) // 2))
    return canvas
