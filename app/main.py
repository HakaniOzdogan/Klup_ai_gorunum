"""Siber Güvenlik ve Yapay Zeka Topluluğu — Stand Haftası AI Filtre Uygulaması.

Çalıştırma: streamlit run app/main.py
"""

import sys
import time
from pathlib import Path

import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.filters.preview_cartoon import apply_preview
from app.filters.style_transfer import run_style_transfer
from app.frames.compose_frame import compose
from app.utils.camera import bgr_to_pil, uploaded_file_to_bgr
from app.utils.local_server import ensure_server_running, file_url, make_qr_image
from app.utils.save_export import image_to_bytes, save_result

st.set_page_config(
    page_title="SGYZ Topluluğu — AI Filtre Standı",
    page_icon="🛡️",
    layout="centered",
)

st.title("🛡️ Siber Güvenlik ve Yapay Zeka Topluluğu")
st.subheader("Stand Haftası — AI Filtre Uygulaması")

if "captured_frame" not in st.session_state:
    st.session_state.captured_frame = None
if "result_image" not in st.session_state:
    st.session_state.result_image = None
if "last_saved_url" not in st.session_state:
    st.session_state.last_saved_url = None

theme = st.radio(
    "Tema seç",
    options=["anime", "cyberpunk"],
    format_func=lambda t: "🎨 Anime / Cartoon" if t == "anime" else "🌆 Cyberpunk",
    horizontal=True,
)

source_mode = st.radio(
    "Görüntü kaynağı",
    options=["webcam", "upload"],
    format_func=lambda s: "📷 Canlı Webcam" if s == "webcam" else "🖼️ Fotoğraf Yükle",
    horizontal=True,
)

frame_bgr = None

if source_mode == "webcam":
    camera_image = st.camera_input("Kameraya bak ve fotoğraf çek")
    if camera_image is not None:
        frame_bgr = uploaded_file_to_bgr(camera_image)
else:
    uploaded = st.file_uploader("Bir fotoğraf yükle", type=["png", "jpg", "jpeg"])
    if uploaded is not None:
        frame_bgr = uploaded_file_to_bgr(uploaded)

if frame_bgr is not None:
    st.session_state.captured_frame = frame_bgr

    preview = apply_preview(frame_bgr, theme)
    st.image(
        bgr_to_pil(preview),
        caption="Hızlı önizleme (gerçek zamanlı, hafif filtre)",
        use_container_width=True,
    )

    if st.button("✨ Kaliteli Dönüşümü Uygula ve Çerçevele", type="primary"):
        with st.spinner("Sanatçı elin değiyor... birkaç saniye sürebilir"):
            start = time.time()
            stylized_bgr = run_style_transfer(frame_bgr, theme)
            stylized_pil = bgr_to_pil(stylized_bgr)
            framed = compose(stylized_pil, theme)
            elapsed = time.time() - start

        st.session_state.result_image = framed
        st.caption(f"İşleme süresi: {elapsed:.1f} sn")

if st.session_state.result_image is not None:
    st.divider()
    st.image(st.session_state.result_image, caption="Sonuç", use_container_width=True)

    col1, col2 = st.columns(2)
    with col1:
        if st.button("💾 Kaydet ve QR Kod Üret"):
            path = save_result(st.session_state.result_image, theme)
            ensure_server_running()
            url = file_url(path.name)
            st.session_state.last_saved_url = url
            st.success(f"Kaydedildi: {path.name}")
    with col2:
        st.download_button(
            "⬇️ İndir (bu bilgisayara)",
            data=image_to_bytes(st.session_state.result_image),
            file_name=f"sgyz_{theme}.png",
            mime="image/png",
        )

    if st.session_state.get("last_saved_url"):
        st.divider()
        st.caption("📱 Aynı WiFi ağındaki telefonla QR kodu okutarak indir:")
        qr_col, url_col = st.columns([1, 2])
        with qr_col:
            st.image(make_qr_image(st.session_state.last_saved_url), width=180)
        with url_col:
            st.code(st.session_state.last_saved_url, language=None)
