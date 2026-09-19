"""Çekim anında uygulanan 'ağır' stil dönüşümü.

Şu an için ONNX tabanlı bir anime stil-transfer modeli entegre edilmedi
(bkz. PLAN.md Aşama 3 — model seçimi ve CPU performans testi bekleniyor).
Bu modül, model gelene kadar arayüzün uçtan uca çalışmasını sağlayan,
klasik görüntü işleme tabanlı ama daha güçlü/detaylı bir "kaliteli mod"
uygular. `run_style_transfer` imzası sabit tutulacak; model eklenince
sadece bu fonksiyonun içi değişecek.
"""

import cv2
import numpy as np

from app.filters.preview_cartoon import cartoonify, cyberpunk_preview

_ANIME_MODEL = None  # ileride: onnxruntime.InferenceSession
_ANIME_MODEL_LOAD_ATTEMPTED = False


def _try_load_anime_model():
    """ONNX anime modelini (varsa) yükler. Model dosyası yoksa None döner."""
    global _ANIME_MODEL, _ANIME_MODEL_LOAD_ATTEMPTED
    if _ANIME_MODEL_LOAD_ATTEMPTED:
        return _ANIME_MODEL
    _ANIME_MODEL_LOAD_ATTEMPTED = True

    from pathlib import Path

    model_path = Path(__file__).parent / "models" / "anime_style.onnx"
    if not model_path.exists():
        return None

    import onnxruntime as ort

    _ANIME_MODEL = ort.InferenceSession(str(model_path), providers=["CPUExecutionProvider"])
    return _ANIME_MODEL


def _anime_style_heavy(frame: np.ndarray) -> np.ndarray:
    """Model varsa ONNX ile, yoksa güçlendirilmiş klasik cartoon efekti ile anime stili üretir."""
    model = _try_load_anime_model()
    if model is not None:
        # TODO: gerçek model girdi/çıktı ön-işleme adımları model seçilince eklenecek.
        pass

    # Fallback: çok geçişli bilateral filtre + güçlü kenar + hafif renk kuantizasyonu.
    result = frame.copy()
    for _ in range(3):
        result = cv2.bilateralFilter(result, d=9, sigmaColor=250, sigmaSpace=250)
    cartoon = cartoonify(result)

    # Renk kuantizasyonu (posterize benzeri) — anime düz-renk hissi için.
    div = 32
    quantized = (cartoon // div) * div + div // 2
    return quantized.astype(np.uint8)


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
