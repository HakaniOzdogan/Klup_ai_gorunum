"""Görüntü kaynağı yardımcıları: webcam karesi veya yüklenen dosyadan görüntü alma."""

import io

import numpy as np
from PIL import Image


def pil_to_bgr(image: Image.Image) -> np.ndarray:
    """PIL (RGB) görüntüsünü OpenCV'nin beklediği BGR numpy dizisine çevirir."""
    rgb = np.array(image.convert("RGB"))
    return rgb[:, :, ::-1].copy()


def bgr_to_pil(frame: np.ndarray) -> Image.Image:
    """OpenCV BGR numpy dizisini PIL (RGB) görüntüsüne çevirir."""
    rgb = frame[:, :, ::-1]
    return Image.fromarray(rgb)


def uploaded_file_to_bgr(uploaded_file) -> np.ndarray:
    """Streamlit'in `st.file_uploader`/`st.camera_input` çıktısını BGR diziye çevirir."""
    image = Image.open(io.BytesIO(uploaded_file.getvalue()))
    return pil_to_bgr(image)
