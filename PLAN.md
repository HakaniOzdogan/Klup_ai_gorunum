# Uygulama Planı — Stand Haftası AI Filtre Uygulaması

Bkz. [PRODUCT.md](PRODUCT.md) için ürün kararları ve kapsam.

## Genel mimari

```
[Kamera/Webcam veya Yüklenen Fotoğraf]
            │
            ▼
   ┌─────────────────┐
   │  Streamlit UI    │  ← tema seçimi (anime/cyberpunk), canlı/yükleme modu, "Çek" butonu
   └────────┬────────┘
            │
   ┌────────▼────────┐
   │ Hafif önizleme   │  ← OpenCV cartoon filtresi, her karede (canlı modda)
   │ (gerçek zamanlı) │
   └────────┬────────┘
            │  [Çek butonuna basıldığında]
   ┌────────▼────────┐
   │ Ağır AI stil     │  ← AnimeGAN / cyberpunk stil transfer modeli
   │ transferi        │     (birkaç saniye, spinner gösterilir)
   └────────┬────────┘
            │
   ┌────────▼────────┐
   │ Çerçeveleme      │  ← seçilen temanın PNG çerçevesi + kulüp logosu overlay
   └────────┬────────┘
            │
   ┌────────▼────────┐
   │ Sonuç ekranı     │  ← büyük gösterim + indirme/QR
   └─────────────────┘
```

## Aşama 1 — İskelet ve proje yapısı ✅

- [x] Python sanal ortam kurulumu (`venv`), `requirements.txt` taslağı
      (streamlit, opencv-python, pillow, numpy, onnxruntime, qrcode).
- [x] Klasör yapısı:
  ```
  app/
    main.py                 # Streamlit giriş noktası
    filters/
      preview_cartoon.py    # hızlı OpenCV önizleme filtresi
      style_transfer.py     # ağır AI stil transferi (anime + cyberpunk)
    frames/
      anime_frame.png       # anime tema çerçevesi (şeffaf PNG, orta boş)
      cyberpunk_frame.png   # cyberpunk tema çerçevesi
      compose_frame.py      # sonucu çerçeveye yerleştiren fonksiyon
    assets/
      logo.png              # kulüp logosu (şeffaf arka plan)
    utils/
      camera.py             # webcam/görüntü yükleme yardımcıları
      save_export.py        # kayıt + QR kod üretimi
  requirements.txt
  README.md
  ```
- [x] `main.py` içinde temel Streamlit sayfa iskeleti: tema seçici, kaynak seçici
      (webcam/yükleme), boş önizleme alanı.

## Aşama 2 — Hızlı önizleme filtresi (canlı mod) ✅ (temel) / ⏳ (performans testi)

- [x] OpenCV tabanlı cartoon-benzeri filtre: bilateral filter + kenar tespiti
      (adaptive threshold) + renk kuantizasyonu — bkz. klasik "cartoonify" tekniği.
- [x] Streamlit'te `st.camera_input` ile kare yakalama (anlık fotoğraf; gerçek akan
      video önizleme için `streamlit-webrtc` gerekiyorsa Aşama 6'da değerlendirilecek).
- [x] Cyberpunk önizlemesi için ayrı hafif filtre: HSV ton kaydırma (neon) + Canny
      kenar + glow.
- [ ] Performans testi: standart laptopta FPS ölçümü, gerekirse çözünürlük düşürme.
      (Gerçek stand donanımında test edilecek.)

## Aşama 3 — Ağır AI stil transferi (çekim anı) ⏳

- [x] `run_style_transfer` arayüzü ve fallback: gerçek model gelene kadar çok geçişli
      bilateral filtre + renk kuantizasyonu (anime) ve çok katmanlı glitch/glow (cyberpunk)
      ile "kaliteli mod" hissi veren klasik işleme. `filters/style_transfer.py` ONNX model
      dosyası (`app/filters/models/anime_style.onnx`) bulursa otomatik kullanacak şekilde
      hazır (henüz model entegre edilmedi).
- [ ] Anime/cartoon dönüşümü için hazır, CPU'da makul sürede çalışan gerçek bir model
      seçimi (örn. ONNX'e çevrilmiş AnimeGANv2/v3 varyantı — lisans + CPU süresi test edilecek).
- [ ] Cyberpunk için gerçek bir stil-transfer modeli bulunursa değerlendirilecek;
      bulunamazsa mevcut klasik-işleme fallback'i kalıcı çözüm olarak kabul edilecek.
- [x] "Çek" butonuna basıldığında: kare dondurulur → spinner/yükleniyor animasyonu →
      dönüşüm çalıştırılır → süre ölçülüp ekranda gösterilir.
- [ ] Süre testi: standart laptopta gerçek işlem süresi ölçülüp bekleme mesajı buna göre
      ayarlanacak.

## Aşama 4 — Çerçeve ve logo tasarımı ✅

- [x] `compose_frame.py`: verilen stilize görüntüyü doğru boyut/oranla pencereye sığdırıp
      PNG olarak birleştiren fonksiyon.
- [x] Kulüp logosu Real-ESRGAN ile 4x upscale edilip `app/assets/logo.png` olarak kaydedildi
      (bkz. `scripts/prepare_assets.py`).
- [x] **Anime çerçevesi** üretildi: altın/lacivert gradyan kenarlık, sıcak halo, yıldız deseni
      → `app/frames/anime_frame.png` (`scripts/generate_frames.py` ile üretilir).
- [x] **Cyberpunk çerçevesi** üretildi: neon camgöbeği/mor kontur, devre deseni kenar bandı,
      köşe HUD-bracket motifleri → `app/frames/cyberpunk_frame.png`.
- [x] Pencere koordinatları `app/frames/layout.py`'de tek kaynaktan yönetiliyor
      (`generate_frames.py` ve `compose_frame.py` arasında paylaşılıyor).
- [x] Türkçe karakter font sorunu çözüldü (Exo 2, WOFF→TTF dönüşümüyle).

## Aşama 5 — Kayıt, indirme ve paylaşım ✅ (temel) / ⏳ (QR)

- [x] Sonuç görüntüsü zaman damgalı dosya adıyla `output/` klasörüne kaydedilir.
- [x] Streamlit'te "İndir" butonu (`st.download_button`) ile PNG indirme.
- [ ] Basit QR kod üretimi (`qrcode` kütüphanesi kuruldu, entegrasyon henüz yapılmadı) ile,
      aynı ağdaki bir sunucu üzerinden fotoğrafı telefona indirme imkanı (opsiyonel).

## Aşama 6 — Uçtan uca test ve stand provası

- [ ] Farklı ışık koşullarında webcam testi.
- [ ] Yüklenen fotoğraf akışının testi.
- [ ] İki temanın da uçtan uca (önizleme → çekim → çerçeveleme → indirme) testi.
- [ ] Standart laptop üzerinde tam performans/gecikme ölçümü ve gerekirse
      çözünürlük/model küçültme ayarı.
- [ ] Kısa bir kullanım kılavuzu (standda görevli öğrenciler için) hazırlanması.

## Açık teknik kararlar (ilerledikçe netleşecek)

- Canlı video akışı için `st.camera_input` mı yoksa `streamlit-webrtc` mü kullanılacağı —
  Aşama 2'de pratikte test edilip karar verilecek.
- Anime stil transferi için tam olarak hangi hazır model/ağırlık dosyasının kullanılacağı —
  Aşama 3'te lisans ve CPU performansına göre seçilecek.
- Cyberpunk temasının "gerçek AI" mı yoksa "klasik görüntü işleme ile sahte-AI görünüm" mü
  olacağı — Aşama 3'teki performans testine göre kesinleşecek.
