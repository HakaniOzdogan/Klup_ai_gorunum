"""Sonuç görüntüsünü kaydetme ve indirme/paylaşım yardımcıları."""

import io
from datetime import datetime
from pathlib import Path

from PIL import Image

OUTPUT_DIR = Path(__file__).resolve().parent.parent.parent / "output"


def save_result(image: Image.Image, theme: str) -> Path:
    """Sonuç görüntüsünü zaman damgalı dosya adıyla output/ klasörüne kaydeder."""
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    file_path = OUTPUT_DIR / f"{theme}_{timestamp}.png"
    image.convert("RGB").save(file_path, format="PNG")
    return file_path


def image_to_bytes(image: Image.Image) -> bytes:
    """Streamlit indirme butonu için görüntüyü PNG byte dizisine çevirir."""
    buffer = io.BytesIO()
    image.convert("RGB").save(buffer, format="PNG")
    return buffer.getvalue()
