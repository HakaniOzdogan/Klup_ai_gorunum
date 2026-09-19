"""output/ klasörünü yerel ağda sunan hafif HTTP sunucusu + QR kod üretimi.

Standdaki bir telefon/tablet, aynı WiFi ağındaysa üretilen QR kodu okutarak
kaydedilen fotoğrafı doğrudan indirebilir.
"""

import functools
import http.server
import socket
import threading
from pathlib import Path

import qrcode
from PIL import Image

OUTPUT_DIR = Path(__file__).resolve().parent.parent.parent / "output"
PORT = 8321

_server_thread = None
_server_lock = threading.Lock()


def get_local_ip() -> str:
    """Bu makinenin yerel ağdaki IP adresini bulur (internet bağlantısı gerekmez)."""
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
    except OSError:
        ip = "127.0.0.1"
    finally:
        s.close()
    return ip


def ensure_server_running() -> None:
    """output/ klasörünü sunan HTTP sunucusunu (henüz başlamadıysa) arka planda başlatır."""
    global _server_thread
    with _server_lock:
        if _server_thread is not None and _server_thread.is_alive():
            return

        OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
        handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(OUTPUT_DIR))
        httpd = http.server.ThreadingHTTPServer(("0.0.0.0", PORT), handler)

        _server_thread = threading.Thread(target=httpd.serve_forever, daemon=True)
        _server_thread.start()


def file_url(filename: str) -> str:
    """Verilen dosya adının yerel ağdan erişilebilir URL'sini döner."""
    return f"http://{get_local_ip()}:{PORT}/{filename}"


def make_qr_image(url: str) -> Image.Image:
    """Verilen URL için bir QR kod görüntüsü üretir."""
    qr = qrcode.QRCode(box_size=8, border=2)
    qr.add_data(url)
    qr.make(fit=True)
    return qr.make_image(fill_color="black", back_color="white").convert("RGB")
