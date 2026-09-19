"""Kaynak logoyu Real-ESRGAN ile 4x upscale edip app/assets/logo.png olarak kaydeder.

Kullanım:
    .venv\\Scripts\\python scripts\\prepare_assets.py <kaynak_görsel_yolu>

Not: basicsr paketi, güncel torchvision sürümlerinde kaldırılan
`torchvision.transforms.functional_tensor` modülünü import etmeye çalışıyor.
Bu script, gerekirse basicsr'ın `degradations.py` dosyasını otomatik yamalar
(`functional_tensor` -> `functional`).
"""

import sys
from pathlib import Path

import cv2

MODEL_PATH = Path(__file__).resolve().parent.parent / "app" / "filters" / "models" / "RealESRGAN_x4plus.pth"
MODEL_URL = "https://github.com/xinntao/Real-ESRGAN/releases/download/v0.1.0/RealESRGAN_x4plus.pth"


def _patch_basicsr_if_needed() -> None:
    import basicsr

    degradations_path = Path(basicsr.__file__).parent / "data" / "degradations.py"
    content = degradations_path.read_text(encoding="utf-8")
    old = "from torchvision.transforms.functional_tensor import rgb_to_grayscale"
    new = "from torchvision.transforms.functional import rgb_to_grayscale"
    if old in content:
        degradations_path.write_text(content.replace(old, new), encoding="utf-8")
        print(f"basicsr yamalandı: {degradations_path}")


def _ensure_model() -> None:
    if MODEL_PATH.exists():
        return
    import urllib.request

    MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
    print(f"Model indiriliyor: {MODEL_URL}")
    urllib.request.urlretrieve(MODEL_URL, MODEL_PATH)
    print("Model indirildi.")


def upscale(source_path: Path, dest_path: Path, max_side: int = 1600) -> None:
    _patch_basicsr_if_needed()
    _ensure_model()

    from basicsr.archs.rrdbnet_arch import RRDBNet
    from realesrgan import RealESRGANer

    model = RRDBNet(num_in_ch=3, num_out_ch=3, num_feat=64, num_block=23, num_grow_ch=32, scale=4)
    upsampler = RealESRGANer(
        scale=4,
        model_path=str(MODEL_PATH),
        model=model,
        tile=0,
        tile_pad=10,
        pre_pad=0,
        half=False,
    )

    img = cv2.imread(str(source_path), cv2.IMREAD_UNCHANGED)
    if img is None:
        raise FileNotFoundError(f"Görsel okunamadı: {source_path}")

    if img.shape[2] == 4:
        bgr, alpha = img[:, :, :3], img[:, :, 3]
    else:
        bgr, alpha = img, None

    output, _ = upsampler.enhance(bgr, outscale=4)

    if alpha is not None:
        alpha_up = cv2.resize(alpha, (output.shape[1], output.shape[0]), interpolation=cv2.INTER_LANCZOS4)
        output = cv2.merge([output[:, :, 0], output[:, :, 1], output[:, :, 2], alpha_up])

    from PIL import Image

    mode = "RGBA" if output.shape[2] == 4 else "RGB"
    channels = output[:, :, [2, 1, 0, 3]] if mode == "RGBA" else output[:, :, ::-1]
    pil_img = Image.fromarray(channels, mode=mode)
    pil_img.thumbnail((max_side, max_side), Image.LANCZOS)

    dest_path.parent.mkdir(parents=True, exist_ok=True)
    pil_img.save(dest_path, optimize=True)
    print(f"Kaydedildi: {dest_path} ({pil_img.size[0]}x{pil_img.size[1]})")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Kullanım: python scripts/prepare_assets.py <kaynak_görsel_yolu>")
        sys.exit(1)

    source = Path(sys.argv[1])
    dest = Path(__file__).resolve().parent.parent / "app" / "assets" / "logo.png"
    upscale(source, dest)
