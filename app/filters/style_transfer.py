"""Çekim anında uygulanan 'ağır' stil dönüşümü.

Anime teması için AnimeGANv2 (face_paint_512_v2) ONNX modeli kullanılır
(bkz. app/filters/models/anime_style.onnx — MIT lisanslı,
Kazuhito00/AnimeGANv2-ONNX-Sample, bryandlee/animegan2-pytorch'un ONNX
exportu). Model dosyası bulunamazsa klasik görüntü işleme fallback'ine
düşülür, böylece model dosyası eksik bir ortamda da uygulama çalışmaya
devam eder.
"""

from pathlib import Path

import cv2
import numpy as np

from app.filters.preview_cartoon import cartoonify, cyberpunk_preview

_ANIME_MODEL_PATH = Path(__file__).parent / "models" / "anime_style.onnx"
_ANIME_INPUT_SIZE = 512

_ANIME_MODEL = None
_ANIME_MODEL_LOAD_ATTEMPTED = False


def _try_load_anime_model():
    """ONNX anime modelini (varsa) yükler. Model dosyası yoksa None döner."""
    global _ANIME_MODEL, _ANIME_MODEL_LOAD_ATTEMPTED
    if _ANIME_MODEL_LOAD_ATTEMPTED:
        return _ANIME_MODEL
    _ANIME_MODEL_LOAD_ATTEMPTED = True

    if not _ANIME_MODEL_PATH.exists():
        return None

    import onnxruntime as ort

    _ANIME_MODEL = ort.InferenceSession(str(_ANIME_MODEL_PATH), providers=["CPUExecutionProvider"])
    return _ANIME_MODEL


def _anime_style_onnx(frame: np.ndarray, session) -> np.ndarray:
    """AnimeGANv2 ONNX modeliyle anime stilizasyonu uygular.

    Model 512x512 RGB girdi bekler, [-1, 1] aralığına normalize edilmiş,
    CHW formatında. Çıktı aynı formatta döner ve [0, 255] BGR'ye çevrilir.
    Girdi/çıktı en-boy oranı korunarak orijinal boyuta geri ölçeklenir.
    """
    original_h, original_w = frame.shape[:2]

    resized = cv2.resize(frame, (_ANIME_INPUT_SIZE, _ANIME_INPUT_SIZE))
    rgb = cv2.cvtColor(resized, cv2.COLOR_BGR2RGB).astype(np.float32)
    x = rgb.transpose(2, 0, 1)
    x = x / 127.5 - 1.0
    x = x.reshape(1, 3, _ANIME_INPUT_SIZE, _ANIME_INPUT_SIZE)

    input_name = session.get_inputs()[0].name
    output_name = session.get_outputs()[0].name
    result = session.run([output_name], {input_name: x})[0]

    result = np.squeeze(result)
    result = (result * 0.5 + 0.5).clip(0, 1) * 255
    result = result.transpose(1, 2, 0).astype(np.uint8)
    result = cv2.cvtColor(result, cv2.COLOR_RGB2BGR)

    return cv2.resize(result, (original_w, original_h))


def _anime_style_fallback(frame: np.ndarray) -> np.ndarray:
    """Model dosyası yoksa kullanılan klasik görüntü işleme tabanlı anime hissi."""
    result = frame.copy()
    for _ in range(3):
        result = cv2.bilateralFilter(result, d=9, sigmaColor=250, sigmaSpace=250)
    cartoon = cartoonify(result)

    # Renk kuantizasyonu (posterize benzeri) — anime düz-renk hissi için.
    div = 32
    quantized = (cartoon // div) * div + div // 2
    return quantized.astype(np.uint8)


def _anime_style_heavy(frame: np.ndarray) -> np.ndarray:
    """Model varsa ONNX ile, yoksa klasik cartoon efekti ile anime stili üretir."""
    model = _try_load_anime_model()
    if model is not None:
        return _anime_style_onnx(frame, model)
    return _anime_style_fallback(frame)


def _cyberpunk_style_heavy(frame: np.ndarray) -> np.ndarray:
    """Cyberpunk temasının 'kaliteli mod' işlemesi: çok katmanlı neon/glitch efekti."""
    base = cyberpunk_preview(frame)

    # Glitch: rastgele yatay şeritlerde renk kanalı kaydırma.
    glitched = base.copy()
    h, w = glitched.shape[:2]
    rng = np.random.default_rng(seed=42)
    num_bands = max(3, h // 60)
    for _ in range(num_bands):
        y = rng.integers(0, h - 10)
        band_h = rng.integers(4, 10)
        shift = rng.integers(-15, 15)
        glitched[y : y + band_h] = np.roll(glitched[y : y + band_h], shift, axis=1)

    # Ekstra neon glow katmanı.
    glow = cv2.GaussianBlur(glitched, (0, 0), sigmaX=6)
    result = cv2.addWeighted(glitched, 0.75, glow, 0.5, 0)
    return result


def run_style_transfer(frame_bgr: np.ndarray, theme: str) -> np.ndarray:
    """Seçilen temaya göre 'ağır/kaliteli' stil dönüşümünü uygular.

    Girdi ve çıktı: OpenCV BGR numpy dizisi.
    Bu fonksiyon çekim anında (kullanıcı 'Çek' butonuna bastığında) çağrılır;
    canlı önizlemede kullanılmaz.
    """
    if theme == "cyberpunk":
        return _cyberpunk_style_heavy(frame_bgr)
    return _anime_style_heavy(frame_bgr)
