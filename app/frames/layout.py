"""Çerçeve boyutları ve pencere koordinatları — hem üretim (generate_frames.py)
hem de birleştirme (compose_frame.py) tarafından paylaşılan tek kaynak.
"""

SIZE = 1600
LOGO_HEIGHT = 260
LOGO_TOP = 36
TITLE_Y = LOGO_TOP + LOGO_HEIGHT + 22

# Fotoğrafın yerleştirileceği şeffaf pencere: (sol, üst, sağ, alt)
WINDOW = (110, TITLE_Y + 80, SIZE - 110, SIZE - 180)

CLUB_NAME = "SİBER GÜVENLİK VE YAPAY ZEKA TOPLULUĞU"
UNIV_NAME = "ISPARTA UYGULAMALI BİLİMLER ÜNİVERSİTESİ"
