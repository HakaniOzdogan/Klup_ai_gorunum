"""Stilize edilmiş fotoğrafı tema çerçevesine yerleştiren birleştirme mantığı."""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

FRAMES_DIR = Path(__file__).parent

# Her çerçevenin, stilize fotoğrafın yerleştirileceği şeffaf pencere koordinatları
# (sol, üst, sağ, alt) — piksel, çerçeve PNG'sinin kendi boyutuna göre.
FRAME_WINDOWS = {
    "anime": (60, 160, 940, 940),
    "cyberpunk": (60, 160, 940, 940),
}

FRAME_FILES = {
    "anime": FRAMES_DIR / "anime_frame.png",
    "cyberpunk": FRAMES_DIR / "cyberpunk_frame.png",
}


def _placeholder_frame(theme: str, size: tuple[int, int] = (1000, 1000)) -> Image.Image:
    """Gerçek tasarım hazır olana kadar kullanılan basit yer tutucu çerçeve."""
    colors = {
        "anime": ((255, 200, 60, 255), (20, 30, 90, 255)),
        "cyberpunk": ((0, 255, 220, 255), (10, 5, 30, 255)),
    }
    accent, bg = colors.get(theme, colors["anime"])

    frame = Image.new("RGBA", size, bg)
    draw = ImageDraw.Draw(frame)
    border = 30
    draw.rectangle(
        [border, border, size[0] - border, size[1] - border],
        outline=accent,
        width=8,
    )
    # pencereyi şeffaflaştır
    left, top, right, bottom = FRAME_WINDOWS[theme]
    hole = Image.new("RGBA", (right - left, bottom - top), (0, 0, 0, 0))
    frame.paste(hole, (left, top))

    label = "SİBER GÜVENLİK VE YAPAY ZEKA TOPLULUĞU"
    try:
        font = ImageFont.truetype("arial.ttf", 28)
    except OSError:
        font = ImageFont.load_default()
    draw.text((border + 10, border + 10), label, fill=accent, font=font)

    return frame


def load_frame(theme: str) -> Image.Image:
    """Tema çerçevesini diskten yükler; yoksa yer tutucu üretir."""
    frame_path = FRAME_FILES.get(theme)
    if frame_path and frame_path.exists():
        return Image.open(frame_path).convert("RGBA")
    return _placeholder_frame(theme)


def compose(stylized_image: Image.Image, theme: str) -> Image.Image:
    """Stilize edilmiş fotoğrafı seçilen temanın çerçevesine ortalayarak yerleştirir."""
    frame = load_frame(theme)
    left, top, right, bottom = FRAME_WINDOWS.get(theme, FRAME_WINDOWS["anime"])
    window_w, window_h = right - left, bottom - top

    photo = stylized_image.convert("RGBA")
    photo_ratio = photo.width / photo.height
    window_ratio = window_w / window_h

    if photo_ratio > window_ratio:
        new_h = window_h
        new_w = int(new_h * photo_ratio)
    else:
        new_w = window_w
        new_h = int(new_w / photo_ratio)
    photo = photo.resize((new_w, new_h), Image.LANCZOS)

    crop_left = (new_w - window_w) // 2
    crop_top = (new_h - window_h) // 2
    photo = photo.crop((crop_left, crop_top, crop_left + window_w, crop_top + window_h))

    result = frame.copy()
    result.paste(photo, (left, top), photo)
    return result
