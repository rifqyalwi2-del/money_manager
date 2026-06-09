# components/header.py
# ─────────────────────────────────────────────────────────
#  CATATAN: render_header() dan render_risk_score_hero()
#  dipanggil langsung dari app.py secara inline untuk
#  menghindari bug Streamlit dengan HTML di nested function.
#  File ini disimpan sebagai dokumentasi struktur komponen.
# ─────────────────────────────────────────────────────────
#
#  Konten header sekarang ada di app.py (section CAMPAIGN BANNER
#  dan RISK SCORE HERO) menggunakan string concatenation
#  agar unsafe_allow_html=True bekerja dengan benar di semua
#  versi Streamlit.
#
#  Kenapa terjadi bug?
#  Streamlit memproses st.markdown() secara streaming per-widget.
#  Ketika dipanggil dari dalam fungsi Python eksternal (bukan
#  langsung di script utama), ada edge case di beberapa versi
#  Streamlit (1.30–1.35) di mana HTML string tidak di-escape
#  dengan benar dan malah di-render sebagai plaintext.
#
#  Solusi paling stable: tulis st.markdown() langsung di
#  body utama app.py tanpa wrapper fungsi untuk komponen
#  hero/header yang mengandung HTML kompleks.
# ─────────────────────────────────────────────────────────

def render_header():
    """Stub — implementasi ada di app.py secara inline."""
    pass


def render_risk_score_hero(risk_data, ratio_data, personality):
    """Stub — implementasi ada di app.py secara inline."""
    pass