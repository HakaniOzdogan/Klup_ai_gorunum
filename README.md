# SGYZ AI Filtre Standı — Yapay Zekâ ile Anime / Cyberpunk Fotoğraf Kabini

> Isparta Uygulamalı Bilimler Üniversitesi **Siber Güvenlik ve Yapay Zeka Topluluğu**'nun stand haftası için geliştirilen interaktif fotoğraf kabini. Ziyaretçinin webcam görüntüsünü ya da yüklediği fotoğrafı yapay zekâ ile anime veya cyberpunk stiline çevirir, kulüp logolu çerçeveye yerleştirir ve QR kodla telefona indirtir.

| Anime çerçevesi | Cyberpunk çerçevesi |
|---|---|
| ![Anime çerçevesi](app/frames/anime_frame.png) | ![Cyberpunk çerçevesi](app/frames/cyberpunk_frame.png) |

---

## Ne yapar?

Stand haftalarında ziyaretçiyi durduracak, kulübün "yapay zekâ" kimliğini birkaç saniyede gösterecek ve ziyaretçinin yanında bir hatıra götürmesini sağlayacak bir etkinlik gerekir. Bu uygulama standart bir laptop ve webcam ile bunu yapar; GPU gerektirmez.

```
Tema seç → Fotoğraf çek / yükle → Hızlı önizleme → AI dönüşümü + çerçeve → QR ile telefona indir
```

## Öne çıkan özellikler

| | Özellik | Ne işe yarar? |
|---|---|---|
| 🎨 | **Anime / Cartoon modu** | AnimeGANv2 (`face_paint_512_v2`) ONNX modeli ile gerçek AI stil transferi; CPU üzerinde ONNX Runtime ile çalışır. |
| 🌆 | **Cyberpunk modu** | Neon ton kaydırma, Canny kenar + glow ve rastgele yatay glitch şeritleriyle çok katmanlı görüntü işleme efekti. |
| ⚡ | **Hibrit performans** | Önce hafif OpenCV filtresiyle anında önizleme; ağır AI dönüşümü yalnızca butona basıldığında çalışır ve süresi ekranda gösterilir. |
| 📷 | **İki görüntü kaynağı** | Laptop webcam'i (`st.camera_input`) veya PNG/JPG fotoğraf yükleme. |
| 🖼️ | **Kulüp logolu çerçeveler** | Her tema için 1600×1600 şeffaf PNG çerçeve; logo, kulüp adı ve üniversite adı (Exo 2 fontu, Türkçe karakter destekli). |
| 📱 | **QR kodla indirme** | Sonuç `output/` klasörüne kaydedilir; yerel ağda küçük bir HTTP sunucusu açılır ve aynı Wi-Fi'deki telefon QR kodu okutup indirir. |
| 🛟 | **Model yoksa da çalışır** | ONNX modeli indirilmemişse anime modu otomatik olarak klasik görüntü işleme fallback'ine geçer. |

## Nasıl çalışır?

```mermaid
flowchart TD
    A["📷 Webcam (st.camera_input)<br/>veya 🖼️ fotoğraf yükleme"] --> B["Streamlit arayüzü<br/>tema: anime / cyberpunk"]
    B --> C["⚡ Hızlı önizleme<br/>OpenCV: bilateral filtre + kenar + renk kuantizasyonu<br/>(cyberpunk: HSV neon + Canny + glow)"]
    C -->|"✨ Kaliteli Dönüşümü Uygula"| D{Tema}
    D -->|anime| E["🧠 AnimeGANv2 ONNX<br/>ONNX Runtime (CPU)"]
    E -.->|model yoksa| F["Klasik cartoon fallback"]
    D -->|cyberpunk| G["Neon + glitch + glow<br/>çok katmanlı efekt"]
    E --> H["🖼️ Çerçeveleme<br/>compose_frame.py + layout.py"]
    F --> H
    G --> H
    H --> I["Sonuç ekranı"]
    I --> J["⬇️ İndir (PNG)"]
    I --> K["💾 output/ + yerel HTTP sunucu (port 8321)<br/>→ 📱 QR kod"]
```

Çerçevedeki fotoğraf penceresinin koordinatları `app/frames/layout.py` içinde tek kaynaktan tutulur; hem çerçeveyi üreten `scripts/generate_frames.py` hem de fotoğrafı yerleştiren `compose_frame.py` aynı değerleri kullanır.

## Teknik altyapı

| Katman | Teknoloji |
|---|---|
| Arayüz | Streamlit |
| Görüntü işleme | OpenCV, Pillow, NumPy |
| AI stil transferi | AnimeGANv2 (`face_paint_512_v2`, ONNX), ONNX Runtime (CPU) |
| Paylaşım | Python `http.server` (yerel ağ), qrcode |
| Asset hazırlama (yalnızca geliştirme) | Real-ESRGAN ile logo 4x upscale (PyTorch CPU, basicsr) |

---

## Kurulum

```bash
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python scripts\download_models.py
```

`download_models.py`, AnimeGANv2 ONNX modelini `app/filters/models/` klasörüne indirir (büyük dosya olduğu için git'e dahil değildir). Model indirilmese de uygulama fallback ile çalışır.

> `torch`, `torchvision`, `basicsr` ve `realesrgan` yalnızca logo kalitesini yükseltmek için gerekir; stand uygulamasının çalışma zamanı bağımlılığı değildir.

## Çalıştırma

```bash
.venv\Scripts\streamlit run app\main.py
```

QR ile indirme için laptop ve telefonların aynı Wi-Fi ağında olması gerekir.

## Çerçeveleri yeniden üretmek için

```bash
.venv\Scripts\python scripts\generate_frames.py
```

## Logoyu yeniden işlemek için (kalite yükseltme)

```bash
.venv\Scripts\python scripts\prepare_assets.py <kaynak_görsel_yolu>
```

## Proje yapısı

```
app/
├── main.py                 # Streamlit giriş noktası: tema/kaynak seçimi, önizleme, dönüşüm, kayıt + QR
├── filters/
│   ├── preview_cartoon.py  # Hızlı OpenCV önizleme filtreleri (cartoon + cyberpunk)
│   └── style_transfer.py   # Ağır dönüşüm: AnimeGANv2 ONNX + cyberpunk efekti + fallback
├── frames/
│   ├── anime_frame.png     # Anime tema çerçevesi (şeffaf PNG)
│   ├── cyberpunk_frame.png # Cyberpunk tema çerçevesi
│   ├── layout.py           # Fotoğraf penceresi koordinatları (tek kaynak)
│   └── compose_frame.py    # Stilize görüntüyü çerçeveye yerleştirir
├── assets/
│   ├── logo.png            # Kulüp logosu (Real-ESRGAN ile 4x)
│   └── fonts/              # Exo 2 (Türkçe karakter destekli)
└── utils/
    ├── camera.py           # Webcam / yükleme → OpenCV dönüşümleri
    ├── save_export.py      # Zaman damgalı kayıt, PNG byte'ları
    └── local_server.py     # Yerel ağ HTTP sunucusu + QR kod üretimi
scripts/
├── download_models.py      # ONNX modelini indirir
├── generate_frames.py      # Tema çerçevelerini üretir
└── prepare_assets.py       # Logoyu Real-ESRGAN ile 4x upscale eder
output/                     # Kaydedilen sonuç görselleri (git'e dahil değil)
```

## Durum ve yol haritası

Önizleme filtreleri, AI stil transferi, çerçeveler ve QR ile paylaşım tamamlandı. Geliştirme makinesinde (CPU) anime modeli kare başına yaklaşık 0.85–1.2 sn sürdü. Sırada stand provası var: farklı ışık koşullarında webcam testi, stand laptopunda performans ölçümü ve görevli öğrenciler için kısa kullanım kılavuzu.

Ürün kararları: [PRODUCT.md](PRODUCT.md) · Aşama aşama uygulama planı: [PLAN.md](PLAN.md)
