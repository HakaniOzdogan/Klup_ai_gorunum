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

## Aşama 1 — İskelet ve proje yapısı

- [ ] Python sanal ortam kurulumu (`venv`), `requirements.txt` taslağı
      (streamlit, opencv-python, pillow, numpy, torch — CPU sürümü, onnxruntime).
- [ ] Klasör yapısı:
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
- [ ] `main.py` içinde temel Streamlit sayfa iskeleti: tema seçici, kaynak seçici
      (webcam/yükleme), boş önizleme alanı.

## Aşama 2 — Hızlı önizleme filtresi (canlı mod)

- [ ] OpenCV tabanlı cartoon-benzeri filtre: bilateral filter + kenar tespiti
      (adaptive threshold) + renk kuantizasyonu — bkz. klasik "cartoonify" tekniği.
- [ ] Streamlit'te `st.camera_input` veya `streamlit-webrtc` ile canlı kare akışı.
      (Not: `st.camera_input` anlık kare yakalar, gerçek "akan video önizleme" için
      `streamlit-webrtc` gerekebilir — bu noktada hangisinin kurulacağı test edilecek.)
- [ ] Cyberpunk önizlemesi için ayrı hafif filtre: kontrast artırma + renk kanalı
      kaydırma (neon ton) + hafif kenar parlaması.
- [ ] Performans testi: standart laptopta FPS ölçümü, gerekirse çözünürlük düşürme.

## Aşama 3 — Ağır AI stil transferi (çekim anı)

- [ ] Anime/cartoon dönüşümü için hazır, CPU'da makul sürede çalışan bir model seçimi
      (örn. ONNX'e çevrilmiş AnimeGANv2/v3 varyantı — modelin boyutu ve CPU süresi
      standart laptopta test edilecek).
- [ ] Cyberpunk dönüşümü için: hazır bir "cyberpunk stil" modeli yoksa, klasik görüntü
      işleme ile (renk haritası/LUT uygulama, glitch efekti, neon kontur, hafif nokta/tarama
      deseni overlay) sahte-AI görünümlü ama hızlı çalışan bir alternatif hazırlanacak.
      (Gerçek stil-transfer modeli varsa onunla değiştirilebilir.)
- [ ] "Çek" butonuna basıldığında: kare dondurulur → spinner/yükleniyor animasyonu →
      seçilen modelin çalıştırılması → sonuç görüntüsü döner.
- [ ] Süre testi: standart laptopta bir işlemin kaç saniye sürdüğü ölçülür, kullanıcıya
      gösterilecek bekleme mesajı buna göre ayarlanır (örn. "Sanatçı elin değiyor... ~5sn").

## Aşama 4 — Çerçeve ve logo tasarımı

- [ ] Kulüp logosunun (paylaşılan görsel) yüksek çözünürlüklü, şeffaf arka planlı PNG hali
      temin edilecek/işlenecek.
- [ ] **Anime çerçevesi** tasarımı: sıcak renkli kenarlık + logo + tema motifleri
      (Impeccable skill ile tasarım kalitesi kontrol edilecek).
- [ ] **Cyberpunk çerçevesi** tasarımı: koyu/neon renkli kenarlık + logo + matrix/devre motifleri.
- [ ] Her çerçeve, ortasında şeffaf bir "pencere" bırakacak şekilde tasarlanacak;
      stilize edilmiş fotoğraf bu pencereye yerleştirilip logo/motifler üstte kalacak.
- [ ] `compose_frame.py`: verilen stilize görüntüyü doğru boyut/oranla pencereye sığdırıp
      PNG olarak birleştiren fonksiyon.

## Aşama 5 — Kayıt, indirme ve paylaşım

- [ ] Sonuç görüntüsü zaman damgalı dosya adıyla `output/` klasörüne kaydedilir.
- [ ] Streamlit'te "İndir" butonu (`st.download_button`) ile PNG/JPEG indirme.
- [ ] Basit QR kod üretimi (`qrcode` kütüphanesi) ile, aynı ağdaki bir sunucu üzerinden
      fotoğrafı telefona indirme imkanı (opsiyonel, ağ durumuna göre).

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
