"""Hafif, gerçek zamanlı önizleme filtreleri (OpenCV tabanlı, GPU gerektirmez)."""

import cv2
import numpy as np


def cartoonify(frame: np.ndarray) -> np.ndarray:
    """Klasik cartoon efekti: kenar tespiti + bilateral filtre + renk kuantizasyonu."""
    color = cv2.bilateralFilter(frame, d=9, sigmaColor=200, sigmaSpace=200)

    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    gray_blur = cv2.medianBlur(gray, 5)
    edges = cv2.adaptiveThreshold(
        gray_blur,
        255,
        cv2.ADAPTIVE_THRESH_MEAN_C,
        cv2.THRESH_BINARY,
        blockSize=9,
        C=5,
    )
    edges_colored = cv2.cvtColor(edges, cv2.COLOR_GRAY2BGR)

    cartoon = cv2.bitwise_and(color, edges_colored)
    return cartoon


def cyberpunk_preview(frame: np.ndarray) -> np.ndarray:
    """Hafif cyberpunk önizlemesi: kontrast artırma + neon renk kaydırma + kenar parlaması."""
    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV).astype(np.float32)
    hsv[..., 1] = np.clip(hsv[..., 1] * 1.5, 0, 255)  # doygunluk artışı
    hsv[..., 0] = (hsv[..., 0] + 20) % 180  # ton kaydırma (mor/camgöbeği hissi)
    boosted = cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2BGR)

    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    edges = cv2.Canny(gray, 80, 160)
    edges_colored = np.zeros_like(frame)
    edges_colored[..., 0] = edges  # mavi kanalda neon kenar
    edges_colored[..., 2] = edges // 2  # hafif kırmızı-mor katkı

    glow = cv2.GaussianBlur(edges_colored, (0, 0), sigmaX=3)
    result = cv2.addWeighted(boosted, 0.85, glow, 0.6, 0)
    return result


def apply_preview(frame: np.ndarray, theme: str) -> np.ndarray:
    """Seçilen temaya göre hafif önizleme filtresini uygular."""
    if theme == "cyberpunk":
        return cyberpunk_preview(frame)
    return cartoonify(frame)
