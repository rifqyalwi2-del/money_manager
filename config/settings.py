# config/settings.py
APP_TITLE       = "UPebalInflasi"
APP_SUBTITLE    = "Audit Risiko Inflasi Gaya Hidupmu"
CAMPAIGN_TAG    = "#UPebalInflasi"
UNIVERSITY_NAME = "Universitas Pertamina"

COLORS = {
    "primary":        "#059669",
    "primary_light":  "#10B981",
    "accent":         "#F59E0B",
    "danger":         "#DC2626",
    "danger_light":   "#FEE2E2",
    "success":        "#10B981",
    "success_light":  "#D1FAE5",
    "warning":        "#D97706",
    "warning_light":  "#FEF3C7",
    "chart_esensial": "#059669",
    "chart_lifestyle":"#F59E0B",
    "chart_forecast": "#7C3AED",
    "chart_income":   "#34D399",
}

# ── Kategori Pemasukan (Cash In)
KATEGORI_PEMASUKAN = [
    "Uang Saku Bulanan",
    "Beasiswa",
    "Freelance / Part-time",
    "Transfer dari Orang Tua",
    "Hadiah / THR",
    "Penjualan Barang",
    "Lainnya",
]

# ── Kategori Pengeluaran Esensial (Cash Out)
KATEGORI_ESENSIAL = [
    "Makan (Kantin Tiga Saudara / Warteg Kharisma Bahari)",
    "Transportasi Kampus",
    "Kosan/Listrik",
    "Fotokopi/Tugas",
]

# ── Kategori Pengeluaran Lifestyle (Cash Out)
KATEGORI_LIFESTYLE = [
    "Kopi/Minuman (Kafe & Bubble Tea)",
    "Makanan Kekinian (Streetfood, Snack)",
    "Fashion & Aksesoris",
    "Skincare & Perawatan Diri",
    "Hiburan (Bioskop, Konser, Karaoke)",
    "Gadget & Elektronik",
    "Streaming & Langganan Digital",
    "Gaming & Top Up",
    "Online Shopping (Umum)",
    "Transportasi Non-Kampus (Jalan-jalan)",
    "Hangout & Nongkrong",
]

# ── Tipe Transaksi
TIPE_CASH_IN  = "Cash In (Pemasukan)"
TIPE_ESENSIAL = "Cash Out — Kebutuhan Pokok (Esensial)"
TIPE_LIFESTYLE= "Cash Out — Lifestyle (Non-Esensial)"

# ── Risk Thresholds
LIFESTYLE_WARNING_THRESHOLD = 30   # % dari total pengeluaran
LIFESTYLE_DANGER_THRESHOLD  = 50
DAILY_BUDGET_DEFAULT        = 75_000   # Rp (hanya untuk streak calc)

# ── Risk Score Bands
RISK_BANDS = {
    "Aman":    (0,  30),
    "Waspada": (31, 55),
    "Bahaya":  (56, 75),
    "Kritis":  (76, 100),
}

RISK_COLORS = {
    "Aman":    "#10B981",
    "Waspada": "#F59E0B",
    "Bahaya":  "#EF4444",
    "Kritis":  "#7F1D1D",
}

RISK_EMOJI = {
    "Aman":    "✅",
    "Waspada": "⚠️",
    "Bahaya":  "🚨",
    "Kritis":  "💀",
}

PERSONALITY_PROFILES = {
    "Hemat Banget": {
        "range": (0, 20),
        "desc": "Kamu master pengelolaan keuangan kampus! Lifestyle spend-mu sangat terkontrol.",
        "color": "#10B981",
        "emoji": "🏆",
    },
    "Balanced": {
        "range": (21, 35),
        "desc": "Pengeluaranmu cukup seimbang. Tetap jaga konsistensi ya!",
        "color": "#34D399",
        "emoji": "⚖️",
    },
    "Rentan Inflasi": {
        "range": (36, 55),
        "desc": "Hati-hati! Lifestyle spending mulai menggerus pemasukanmu.",
        "color": "#F59E0B",
        "emoji": "📉",
    },
    "Lifestyle Addict": {
        "range": (56, 100),
        "desc": "Darurat finansial! Segera kurangi pengeluaran non-esensial.",
        "color": "#EF4444",
        "emoji": "🔥",
    },
}

BADGES = [
    {"id":"anti_kafe",      "name":"Anti Kafe",       "desc":"0 transaksi kopi dalam 7 hari",                  "emoji":"☕"},
    {"id":"raja_kantin",    "name":"Raja Kantin",      "desc":"80%+ pengeluaran makan di kantin/warteg",         "emoji":"🍱"},
    {"id":"investasi_diri", "name":"Investasi Diri",   "desc":"Fotokopi/Tugas > Streaming dalam sebulan",        "emoji":"📚"},
    {"id":"hemat_streak",   "name":"Hemat Streak",     "desc":"5 hari berturut-turut pengeluaran < pemasukan/30","emoji":"🔥"},
    {"id":"frugal_champion","name":"Frugal Champion",  "desc":"Lifestyle ratio di bawah 20% selama sebulan",     "emoji":"🏅"},
    {"id":"surplus_hunter", "name":"Surplus Hunter",   "desc":"Saldo positif selama 2 minggu berturut-turut",    "emoji":"💰"},
]

CHALLENGES = [
    {
        "id": "frugal_campus",
        "hashtag": "#FrugalCampus",
        "title": "FrugalCampus Challenge",
        "desc": "Kurangi jajan kopi minggu ini! Ganti dengan air putih atau teh kantin.",
        "reward": "Badge 'Anti Kafe' + 50 poin",
        "duration": "7 hari",
        "participants": 247,
        "active": True,
    },
    {
        "id": "kantin_week",
        "hashtag": "#KantinWeek",
        "title": "Kantin Week Challenge",
        "desc": "Makan siang di kantin kampus setiap hari selama seminggu.",
        "reward": "Badge 'Raja Kantin' + 30 poin",
        "duration": "7 hari",
        "participants": 183,
        "active": True,
    },
    {
        "id": "no_streaming",
        "hashtag": "#DigitalDetox",
        "title": "Digital Detox Weekend",
        "desc": "Pause langganan streaming selama akhir pekan ini.",
        "reward": "Badge 'Investasi Diri' + 20 poin",
        "duration": "2 hari",
        "participants": 94,
        "active": False,
    },
]