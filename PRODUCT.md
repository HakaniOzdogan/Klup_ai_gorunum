# Siber Güvenlik ve Yapay Zeka Topluluğu — Stand Haftası Uygulaması

## Amaç

Isparta Uygulamalı Bilimler Üniversitesi Siber Güvenlik ve Yapay Zeka Topluluğu'nun
stand haftasında kullanılacak, ziyaretçilerin görüntüsünü alıp yapay zeka ile
stilize edip kulüp logolu bir çerçeve içinde gösteren ve fotoğraf olarak
kaydedip paylaşmaya izin veren interaktif bir masaüstü/web uygulaması.

## Kullanıcı akışı

1. Ziyaretçi standa gelir.
2. Görüntü kaynağı seçilir:
   - Laptop'a bağlı webcam ile **canlı** görüntü, veya
   - Ziyaretçinin **statik bir fotoğrafını** yükleme.
3. Ziyaretçi iki temadan birini seçer:
   - **Anime/Cartoon** modu
   - **Cyberpunk** modu
4. Canlı modda ekranda **hızlı/hafif bir önizleme filtresi** akıcı şekilde gösterilir
   (gerçek AI dönüşümü değil — sadece "böyle görüneceksin" hissi veren hafif cartoon efekti).
5. Ziyaretçi "Çek" tuşuna bastığında:
   - Anlık kare (veya yüklenen fotoğraf) dondurulur.
   - Seçilen temaya göre **ağır/kaliteli AI stil transferi** uygulanır (birkaç saniye sürebilir,
     bekleme ekranı gösterilir).
   - Sonuç, seçilen temanın **çerçevesi** (kulüp logosu + tema motifleri) içine yerleştirilir.
6. Final görüntü büyük ekranda gösterilir, kaydedilir ve indirilip paylaşılabilir
   (USB/QR kod ile indirme).

## Temalar ve çerçeveler

İki ayrı görsel mod, her biri kendi çerçeve tasarımına sahip:

### 1. Anime/Cartoon modu
- Stil transferi: anime/cartoon tarzı (örn. AnimeGANv2/v3 benzeri bir model).
- Çerçeve: sıcak, canlı renkli, kulüp logosunun (kartal + devre deseni) anime esintili
  bir versiyonu ile süslenmiş çerçeve.

### 2. Cyberpunk modu
- Stil transferi: neon/glitch/koyu-mor-camgöbeği tonlarında cyberpunk görsel dönüşümü.
- Çerçeve: koyu lacivert/neon mor-camgöbeği tonlarında, devre deseni, matrix kod yağmuru
  motifleri, holografik kontur efektleriyle kulüp logosunu öne çıkaran çerçeve.

Kulüp logosu (kartal + devre deseni + kale silueti, lacivert-altın renk paleti)
her iki çerçevede de üst/alt bantta veya köşede sabit olarak yer alır.

## Teknik kısıtlar ve hedefler

- **Donanım**: standart bir laptop (GPU garantisi yok). Ağır işlem gerektiren adımlar
  yalnızca fotoğraf çekimi anında, kısa bir bekleme ile çalıştırılır.
- **Görüntü kaynağı esnekliği**: hem statik resim yükleme hem laptop webcam canlı modu
  desteklenmeli.
- **Teknoloji yığını**: Python (OpenCV, MediaPipe gerekirse, PyTorch tabanlı stil transfer
  modeli) + Streamlit veya Flask tabanlı web arayüzü.
- **Performans stratejisi (hibrit)**:
  - Canlı önizleme: hafif/hızlı OpenCV tabanlı cartoon-benzeri filtre, gerçek zamanlı.
  - Çekim anı: ağır AI stil transfer modeli, birkaç saniyelik işleme süresi kabul edilebilir.
- **Kayıt/paylaşım**: çekilen çerçeveli görüntü PNG/JPEG olarak diske kaydedilir,
  ekranda indirme/QR seçeneği sunulur.

## Kapsam dışı (bu sürüm için)

- Sosyal medyaya otomatik doğrudan paylaşım (API entegrasyonu) — sadece yerel kayıt + QR/USB indirme.
- Çoklu kişi (grup fotoğrafı) özel işleme — tekil kişi odaklı tasarlanır, grup görüntüsü
  gelirse de sistem çökmemeli ama optimize edilmemiş sayılır.
- Video kaydı — yalnızca tekil kare (fotoğraf) çıktısı.
