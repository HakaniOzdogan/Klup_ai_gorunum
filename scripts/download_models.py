"""Çalışma zamanında gereken AI modellerini indirir.

Kullanım:
    .venv\\Scripts\\python scripts\\download_models.py

Model dosyaları büyük olduğu için git deposuna dahil edilmez
(bkz. .gitignore: app/filters/models/). Standdaki laptopta ilk
kurulumdan sonra bu script bir kez çalıştırılmalı (internet gerekir).
"""

import urllib.request
from pathlib import Path

MODELS_DIR = Path(__file__).resolve().parent.parent / "app" / "filters" / "models"

MODELS = {
    "anime_style.onnx": (
        "https://raw.githubusercontent.com/Kazuhito00/AnimeGANv2-ONNX-Sample/main/model/face_paint_512_v2_0.onnx",
        8_594_990,
    ),
}


def download_all() -> None:
    MODELS_DIR.mkdir(parents=True, exist_ok=True)
    for filename, (url, expected_size) in MODELS.items():
        dest = MODELS_DIR / filename
        if dest.exists() and dest.stat().st_size == expected_size:
            print(f"Zaten mevcut: {dest.name}")
            continue

        print(f"İndiriliyor: {filename} ...")
        urllib.request.urlretrieve(url, dest)
        actual_size = dest.stat().st_size
        if actual_size != expected_size:
            print(
                f"UYARI: {filename} boyutu beklenenden farklı "
                f"(beklenen {expected_size}, indirilen {actual_size}). "
                "Dosya bozuk olabilir, tekrar indirmeyi deneyin."
            )
        else:
            print(f"Tamamlandı: {dest}")


if __name__ == "__main__":
    download_all()
