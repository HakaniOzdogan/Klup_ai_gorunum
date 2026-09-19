"""Anime ve cyberpunk tema çerçevelerini üretir.

Kullanım:
    .venv\\Scripts\\python scripts\\generate_frames.py

Çıktı:
    app/frames/anime_frame.png
    app/frames/cyberpunk_frame.png

Her çerçeve 1600x1600, ortada fotoğrafın yerleştirileceği şeffaf bir
pencere bırakır. Boyut/koordinat sabitleri app/frames/layout.py'de
tanımlıdır ve compose_frame.py ile paylaşılır.
"""

import math
import random
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from app.frames.layout import CLUB_NAME, LOGO_HEIGHT, LOGO_TOP, SIZE, TITLE_Y, UNIV_NAME, WINDOW

ASSETS = ROOT / "app" / "assets"
FRAMES_DIR = ROOT / "app" / "frames"
FONT_BOLD = ASSETS / "fonts" / "Exo2-ExtraBold.ttf"
FONT_SEMI = ASSETS / "fonts" / "Exo2-SemiBold.ttf"
LOGO_PATH = ASSETS / "logo.png"


def font(path: Path, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(path), size)


def fit_font(path: Path, text: str, max_width: int, start_size: int, min_size: int = 24) -> ImageFont.FreeTypeFont:
    """Verilen metnin max_width'i aşmayacağı en büyük font boyutunu bulur."""
    size = start_size
    while size > min_size:
        fnt = font(path, size)
        bbox = fnt.getbbox(text)
        if bbox[2] - bbox[0] <= max_width:
            return fnt
        size -= 2
    return font(path, min_size)


def load_logo(max_height: int) -> Image.Image:
    """Logoyu yükler; köşelerdeki siyah kare artıklarını dairesel maskeyle temizler."""
    logo = Image.open(LOGO_PATH).convert("RGBA")
    size = min(logo.size)
    # tuvalin ortasındaki en büyük daireyi maske olarak kullan (amblem zaten dairesel)
    mask = Image.new("L", logo.size, 0)
    mask_draw = ImageDraw.Draw(mask)
    cx, cy = logo.width / 2, logo.height / 2
    r = size / 2
    mask_draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=255)

    r_arr, g_arr, b_arr, a_arr = logo.split()
    import numpy as np

    a_np = np.minimum(np.array(a_arr), np.array(mask))
    logo = Image.merge("RGBA", (r_arr, g_arr, b_arr, Image.fromarray(a_np)))

    ratio = max_height / logo.height
    return logo.resize((int(logo.width * ratio), max_height), Image.LANCZOS)


def draw_window_border(draw: ImageDraw.ImageDraw, window: tuple[int, int, int, int], color, width: int, radius: int):
    draw.rounded_rectangle(window, radius=radius, outline=color, width=width)


def diagonal_gradient(size: tuple[int, int], color_a, color_b) -> Image.Image:
    import numpy as np

    w, h = size
    xs = np.linspace(0, 1, w)
    ys = np.linspace(0, 1, h)
    xv, yv = np.meshgrid(xs, ys)
    t = (xv + yv) / 2
    r = (color_a[0] + (color_b[0] - color_a[0]) * t).astype("uint8")
    g = (color_a[1] + (color_b[1] - color_a[1]) * t).astype("uint8")
    b = (color_a[2] + (color_b[2] - color_a[2]) * t).astype("uint8")
    arr = np.dstack([r, g, b])
    return Image.fromarray(arr, mode="RGB")


def draw_stars(draw: ImageDraw.ImageDraw, canvas_size: int, count: int, color, seed: int = 7):
    rng = random.Random(seed)
    for _ in range(count):
        cx = rng.uniform(0, canvas_size)
        cy = rng.uniform(0, canvas_size)
        # sadece kenar bandına (pencere dışına) yerleştir
        if WINDOW[0] - 40 < cx < WINDOW[2] + 40 and WINDOW[1] - 40 < cy < WINDOW[3] + 40:
            continue
        r = rng.uniform(4, 11)
        draw_star(draw, cx, cy, r, color)


def draw_star(draw: ImageDraw.ImageDraw, cx: float, cy: float, r: float, color):
    points = []
    for i in range(10):
        angle = math.pi / 5 * i - math.pi / 2
        radius = r if i % 2 == 0 else r * 0.42
        points.append((cx + radius * math.cos(angle), cy + radius * math.sin(angle)))
    draw.polygon(points, fill=color)


def text_with_glow(base: Image.Image, text: str, fnt: ImageFont.FreeTypeFont, xy, fill, glow_color, glow_radius=8):
    glow_layer = Image.new("RGBA", base.size, (0, 0, 0, 0))
    glow_draw = ImageDraw.Draw(glow_layer)
    glow_draw.text(xy, text, font=fnt, fill=glow_color)
    glow_layer = glow_layer.filter(ImageFilter.GaussianBlur(glow_radius))
    base.alpha_composite(glow_layer)
    draw = ImageDraw.Draw(base)
    draw.text(xy, text, font=fnt, fill=fill)


def centered_text(draw_target: Image.Image, text: str, fnt: ImageFont.FreeTypeFont, center_x: int, y: int, fill, glow_color=None, glow_radius=8):
    bbox = ImageFont.FreeTypeFont.getbbox(fnt, text)
    text_w = bbox[2] - bbox[0]
    x = center_x - text_w // 2
    if glow_color:
        text_with_glow(draw_target, text, fnt, (x, y), fill, glow_color, glow_radius)
    else:
        draw = ImageDraw.Draw(draw_target)
        draw.text((x, y), text, font=fnt, fill=fill)


# ---------------------------------------------------------------------------
# ANIME / CARTOON ÇERÇEVESİ
# ---------------------------------------------------------------------------

def build_anime_frame() -> Image.Image:
    gold = (255, 200, 60)
    gold_light = (255, 226, 140)
    navy_dark = (12, 20, 56)
    navy_light = (26, 40, 92)
    white = (255, 250, 240)

    canvas = diagonal_gradient((SIZE, SIZE), navy_dark, navy_light).convert("RGBA")

    # köşe ışık parlamaları (radial glow, sıcak/enerjik his)
    glow = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    glow_draw = ImageDraw.Draw(glow)
    for cx, cy, r, alpha in [(SIZE * 0.08, SIZE * 0.06, 420, 90), (SIZE * 0.95, SIZE * 0.95, 380, 70)]:
        glow_draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(*gold, alpha))
    glow = glow.filter(ImageFilter.GaussianBlur(120))
    canvas.alpha_composite(glow)

    draw = ImageDraw.Draw(canvas)

    # dış kenarlık: kalın altın bant + iç ince çizgi
    outer_margin = 26
    draw.rounded_rectangle(
        [outer_margin, outer_margin, SIZE - outer_margin, SIZE - outer_margin],
        radius=48,
        outline=gold,
        width=14,
    )
    draw.rounded_rectangle(
        [outer_margin + 20, outer_margin + 20, SIZE - outer_margin - 20, SIZE - outer_margin - 20],
        radius=36,
        outline=gold_light,
        width=3,
    )

    # yıldız serpiştirme (logodaki yıldız motifini yansıtır)
    draw_stars(draw, SIZE, count=26, color=gold_light, seed=3)

    # pencere kenarlığı (fotoğrafın oturacağı yer) — parlak çift çizgi
    draw_window_border(draw, WINDOW, gold, width=10, radius=28)
    inset = (WINDOW[0] + 14, WINDOW[1] + 14, WINDOW[2] - 14, WINDOW[3] - 14)
    draw_window_border(draw, inset, gold_light, width=3, radius=20)

    # logo — üstte, ortalanmış, yumuşak altın halo ile
    logo = load_logo(max_height=LOGO_HEIGHT)
    logo_x = (SIZE - logo.width) // 2
    halo = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    halo_draw = ImageDraw.Draw(halo)
    hc_x, hc_y, hr = SIZE // 2, LOGO_TOP + LOGO_HEIGHT // 2, LOGO_HEIGHT // 2 + 24
    halo_draw.ellipse([hc_x - hr, hc_y - hr, hc_x + hr, hc_y + hr], fill=(*gold, 110))
    halo = halo.filter(ImageFilter.GaussianBlur(38))
    canvas.alpha_composite(halo)
    canvas.alpha_composite(logo, (logo_x, LOGO_TOP))

    # başlık metni — logonun altı
    title_font = fit_font(FONT_BOLD, CLUB_NAME, max_width=SIZE - 140, start_size=50)
    centered_text(canvas, CLUB_NAME, title_font, SIZE // 2, TITLE_Y, fill=white, glow_color=(*gold, 160), glow_radius=6)

    # alt bant: üniversite adı
    bottom_font = font(FONT_SEMI, 30)
    centered_text(canvas, UNIV_NAME, bottom_font, SIZE // 2, SIZE - 130, fill=gold_light)

    return canvas


# ---------------------------------------------------------------------------
# CYBERPUNK ÇERÇEVESİ
# ---------------------------------------------------------------------------

def draw_circuit_pattern(canvas: Image.Image, color, seed: int = 11, band_only: bool = True):
    """Kenar bandına devre-hattı deseni (yatay/dikey çizgiler + düğüm noktaları) çizer."""
    rng = random.Random(seed)
    draw = ImageDraw.Draw(canvas)
    band = 100  # kenar bandı genişliği

    def in_window(x, y):
        return WINDOW[0] - 10 <= x <= WINDOW[2] + 10 and WINDOW[1] - 10 <= y <= WINDOW[3] + 10

    lines = []
    for _ in range(46):
        edge = rng.choice(["top", "bottom", "left", "right"])
        if edge == "top":
            x0 = rng.uniform(0, SIZE)
            y0 = rng.uniform(0, band)
        elif edge == "bottom":
            x0 = rng.uniform(0, SIZE)
            y0 = rng.uniform(SIZE - band, SIZE)
        elif edge == "left":
            x0 = rng.uniform(0, band)
            y0 = rng.uniform(0, SIZE)
        else:
            x0 = rng.uniform(SIZE - band, SIZE)
            y0 = rng.uniform(0, SIZE)

        if in_window(x0, y0):
            continue

        length = rng.uniform(60, 160)
        direction = rng.choice([0, 90])
        if direction == 0:
            x1, y1 = x0 + length, y0
        else:
            x1, y1 = x0, y0 + length
        lines.append((x0, y0, x1, y1))

    for x0, y0, x1, y1 in lines:
        draw.line([(x0, y0), (x1, y1)], fill=(*color, 200), width=3)
        if rng.random() > 0.5:
            r = rng.uniform(4, 7)
            draw.ellipse([x1 - r, y1 - r, x1 + r, y1 + r], fill=(*color, 230))


def build_cyberpunk_frame() -> Image.Image:
    bg_dark = (6, 8, 22)
    bg_deep = (12, 6, 30)
    neon_cyan = (0, 240, 255)
    neon_magenta = (230, 40, 220)
    white = (225, 250, 255)

    canvas = diagonal_gradient((SIZE, SIZE), bg_dark, bg_deep).convert("RGBA")

    # neon köşe glow (camgöbeği + mor)
    glow = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    glow_draw = ImageDraw.Draw(glow)
    glow_draw.ellipse(
        [-300, -300, 500, 500], fill=(*neon_cyan, 90)
    )
    glow_draw.ellipse(
        [SIZE - 500, SIZE - 500, SIZE + 300, SIZE + 300], fill=(*neon_magenta, 80)
    )
    glow = glow.filter(ImageFilter.GaussianBlur(160))
    canvas.alpha_composite(glow)

    # devre deseni (kenar bandında)
    draw_circuit_pattern(canvas, neon_cyan, seed=21)

    draw = ImageDraw.Draw(canvas)

    # dış kenarlık: ince çift neon çizgi
    outer_margin = 26
    draw.rounded_rectangle(
        [outer_margin, outer_margin, SIZE - outer_margin, SIZE - outer_margin],
        radius=20,
        outline=neon_cyan,
        width=6,
    )
    draw.rounded_rectangle(
        [outer_margin + 14, outer_margin + 14, SIZE - outer_margin - 14, SIZE - outer_margin - 14],
        radius=14,
        outline=neon_magenta,
        width=2,
    )

    # glow katmanı: kenarlık çizgilerini bulanıklaştırıp üstüne ekleyerek neon parlaması
    edge_glow = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    eg_draw = ImageDraw.Draw(edge_glow)
    eg_draw.rounded_rectangle(
        [outer_margin, outer_margin, SIZE - outer_margin, SIZE - outer_margin],
        radius=20,
        outline=neon_cyan,
        width=10,
    )
    edge_glow = edge_glow.filter(ImageFilter.GaussianBlur(14))
    canvas.alpha_composite(edge_glow)

    # pencere kenarlığı — neon çift çizgi
    draw_window_border(draw, WINDOW, neon_cyan, width=8, radius=6)
    inset = (WINDOW[0] + 12, WINDOW[1] + 12, WINDOW[2] - 12, WINDOW[3] - 12)
    draw_window_border(draw, inset, neon_magenta, width=2, radius=4)

    # köşe "bracket" motifleri (HUD/sci-fi hissi)
    bracket_len = 46
    bx0, by0, bx1, by1 = WINDOW
    for (cx, cy, dx, dy) in [
        (bx0, by0, 1, 1), (bx1, by0, -1, 1), (bx0, by1, 1, -1), (bx1, by1, -1, -1)
    ]:
        draw.line([(cx, cy), (cx + dx * bracket_len, cy)], fill=neon_cyan, width=6)
        draw.line([(cx, cy), (cx, cy + dy * bracket_len)], fill=neon_cyan, width=6)

    # logo — üstte, ortalanmış, neon halo ile
    logo = load_logo(max_height=LOGO_HEIGHT)
    logo_x = (SIZE - logo.width) // 2
    halo = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    halo_draw = ImageDraw.Draw(halo)
    hc_x, hc_y, hr = SIZE // 2, LOGO_TOP + LOGO_HEIGHT // 2, LOGO_HEIGHT // 2 + 24
    halo_draw.ellipse([hc_x - hr, hc_y - hr, hc_x + hr, hc_y + hr], fill=(*neon_cyan, 100))
    halo = halo.filter(ImageFilter.GaussianBlur(38))
    canvas.alpha_composite(halo)
    canvas.alpha_composite(logo, (logo_x, LOGO_TOP))

    # başlık metni — neon glow ile
    title_font = fit_font(FONT_BOLD, CLUB_NAME, max_width=SIZE - 140, start_size=48)
    centered_text(
        canvas, CLUB_NAME, title_font, SIZE // 2, TITLE_Y,
        fill=white, glow_color=(*neon_cyan, 200), glow_radius=10,
    )

    bottom_font = font(FONT_SEMI, 28)
    centered_text(
        canvas, UNIV_NAME, bottom_font, SIZE // 2, SIZE - 130,
        fill=(180, 240, 255), glow_color=(*neon_magenta, 120), glow_radius=6,
    )

    return canvas


def main():
    FRAMES_DIR.mkdir(parents=True, exist_ok=True)

    anime = build_anime_frame()
    anime_path = FRAMES_DIR / "anime_frame.png"
    anime.save(anime_path, optimize=True)
    print(f"Kaydedildi: {anime_path}")

    cyberpunk = build_cyberpunk_frame()
    cyberpunk_path = FRAMES_DIR / "cyberpunk_frame.png"
    cyberpunk.save(cyberpunk_path, optimize=True)
    print(f"Kaydedildi: {cyberpunk_path}")


if __name__ == "__main__":
    main()
