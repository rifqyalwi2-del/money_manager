# data/mock_data.py
import pandas as pd
import numpy as np
from datetime import date, timedelta
import random
from config.settings import (
    KATEGORI_ESENSIAL, KATEGORI_LIFESTYLE, KATEGORI_PEMASUKAN,
    TIPE_CASH_IN, TIPE_ESENSIAL, TIPE_LIFESTYLE,
)

random.seed(42)
np.random.seed(42)

AMOUNT_RANGES = {
    "Uang Saku Bulanan":     (1_500_000, 3_000_000, 2_250_000),
    "Beasiswa":              (500_000,   2_000_000, 1_000_000),
    "Freelance / Part-time": (200_000,   1_000_000, 400_000),
    "Transfer dari Orang Tua":(300_000,  1_500_000, 700_000),
    "Makan (Kantin Tiga Saudara / Warteg Kharisma Bahari)": (8_000, 25_000, 12_000),
    "Transportasi Kampus":   (4_000,  30_000, 10_000),
    "Kosan/Listrik":         (300_000,800_000,500_000),
    "Fotokopi/Tugas":        (2_000,  15_000,  5_000),
    "Kopi/Minuman (Kafe & Bubble Tea)":        (15_000,  55_000,  25_000),
    "Makanan Kekinian (Streetfood, Snack)":    (10_000,  40_000,  18_000),
    "Fashion & Aksesoris":                     (50_000, 500_000, 150_000),
    "Skincare & Perawatan Diri":               (30_000, 300_000,  80_000),
    "Hiburan (Bioskop, Konser, Karaoke)":      (25_000, 200_000,  60_000),
    "Gadget & Elektronik":                    (100_000,1_500_000,300_000),
    "Streaming & Langganan Digital":           (17_000, 200_000,  50_000),
    "Gaming & Top Up":                         (10_000, 200_000,  50_000),
    "Online Shopping (Umum)":                  (20_000, 500_000,  80_000),
    "Transportasi Non-Kampus (Jalan-jalan)":   (15_000, 100_000,  35_000),
    "Hangout & Nongkrong":                     (30_000, 200_000,  70_000),
}

NOTES_POOL = {
    "Uang Saku Bulanan":     ["Uang saku bulan ini","Transfer bulanan","Saku dari ortu"],
    "Beasiswa":              ["Beasiswa PPA","Beasiswa Pertamina","Beasiswa prestasi"],
    "Freelance / Part-time": ["Desain logo","Jasa les privat","Proyek freelance"],
    "Transfer dari Orang Tua":["Transfer tambahan","Uang makan tambahan"],
    "Makan (Kantin Tiga Saudara / Warteg Kharisma Bahari)":
        ["Nasi ayam + es teh","Makan siang","Sarapan","Nasi goreng"],
    "Transportasi Kampus":   ["Grab ke kampus","KRL + ojol","Bensin motor","Ojol pulang"],
    "Kosan/Listrik":         ["Bayar kosan bulanan","Token listrik","Wifi kosan"],
    "Fotokopi/Tugas":        ["Print tugas","Fotokopi modul","Jilid laporan"],
    "Kopi/Minuman (Kafe & Bubble Tea)":
        ["Kopi susu kekinian","Boba tea sama temen","Americano after class","Matcha latte"],
    "Makanan Kekinian (Streetfood, Snack)":
        ["Seblak kampus","Mie gacoan","Jajanan viral","Snack sore"],
    "Fashion & Aksesoris":
        ["Baju thrift","Shopee haul fashion","Aksesoris baru","Sepatu sale"],
    "Skincare & Perawatan Diri":
        ["Sunscreen habis","Skincare routine","Parfum baru","Vitamin C serum"],
    "Hiburan (Bioskop, Konser, Karaoke)":
        ["Nonton bioskop","Karaoke sama angkatan","Tiket konser","Wahana weekend"],
    "Gadget & Elektronik":
        ["Earphone baru","Charger rusak","Flash sale gadget","Mouse wireless"],
    "Streaming & Langganan Digital":
        ["Netflix bulanan","Spotify Premium","Disney+ langganan","YouTube Premium"],
    "Gaming & Top Up":
        ["Top up Mobile Legends","Steam sale","Top up Genshin","PUBG UC"],
    "Online Shopping (Umum)":
        ["Shopee checkout","Flash sale midnight","Tokopedia haul","Voucher diskon"],
    "Transportasi Non-Kampus (Jalan-jalan)":
        ["Grab ke mall","Ojol jalan-jalan","Bensin motor weekend"],
    "Hangout & Nongkrong":
        ["Makan malam di mall","Cafe bareng","Weekend outing","Boba sambil jalan"],
}

def _tri(cat): 
    lo, hi, mode = AMOUNT_RANGES.get(cat, (10_000, 50_000, 20_000))
    return int(round(np.random.triangular(lo, mode, hi) / 1000) * 1000)

def generate_transactions(n_days: int = 60) -> pd.DataFrame:
    today = date.today()
    rows  = []

    for day_offset in range(n_days):
        d = today - timedelta(days=day_offset)

        # Cash In: awal bulan
        if d.day == 1:
            cat = "Uang Saku Bulanan"
            rows.append({"date":pd.Timestamp(d),"flow":"Cash In",
                         "tipe":TIPE_CASH_IN,"kategori":cat,
                         "amount":_tri(cat),"notes":random.choice(NOTES_POOL[cat])})

        # Kadang transfer tambahan
        if d.day == 15 and random.random() < 0.4:
            cat = "Transfer dari Orang Tua"
            rows.append({"date":pd.Timestamp(d),"flow":"Cash In",
                         "tipe":TIPE_CASH_IN,"kategori":cat,
                         "amount":_tri(cat),"notes":random.choice(NOTES_POOL[cat])})

        # Kosan awal bulan
        if d.day <= 5 and random.random() < 0.4:
            cat = "Kosan/Listrik"
            rows.append({"date":pd.Timestamp(d),"flow":"Cash Out",
                         "tipe":TIPE_ESENSIAL,"kategori":cat,
                         "amount":_tri(cat),"notes":random.choice(NOTES_POOL[cat])})

        # Pengeluaran harian
        n_txs = random.randint(1,3) if d.weekday()>=5 else random.randint(2,5)
        for _ in range(n_txs):
            if random.random() < 0.65:
                cats = [c for c in KATEGORI_ESENSIAL if c != "Kosan/Listrik"]
                cat  = random.choice(cats)
                tipe = TIPE_ESENSIAL
            else:
                cat  = random.choice(KATEGORI_LIFESTYLE)
                tipe = TIPE_LIFESTYLE
            rows.append({"date":pd.Timestamp(d),"flow":"Cash Out",
                         "tipe":tipe,"kategori":cat,
                         "amount":_tri(cat),"notes":random.choice(NOTES_POOL.get(cat,["—"]))})

    df = pd.DataFrame(rows)
    df["date"] = pd.to_datetime(df["date"])
    return df.sort_values("date", ascending=False).reset_index(drop=True)


def get_daily_totals(df: pd.DataFrame) -> pd.DataFrame:
    """Net harian (Cash In - Cash Out) untuk forecasting."""
    _empty = pd.DataFrame(columns=["date","total","net"])
    if df is None or df.empty:
        return _empty
    df = df.copy()
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df = df.dropna(subset=["date"])
    if df.empty:
        return _empty
    df["signed"] = df.apply(
        lambda r: int(r["amount"]) if r["flow"]=="Cash In" else -int(r["amount"]), axis=1
    )
    daily = df.groupby(df["date"].dt.date).agg(
        total=("amount","sum"), net=("signed","sum")
    ).reset_index()
    daily.columns = ["date","total","net"]
    daily["date"] = pd.to_datetime(daily["date"])
    return daily.sort_values("date")


def get_monthly_summary(df: pd.DataFrame) -> pd.DataFrame:
    _empty = pd.DataFrame(columns=["month","cash_in","cash_out","saldo"])
    if df is None or df.empty:
        return _empty
    df2 = df.copy()
    df2["date"]  = pd.to_datetime(df2["date"], errors="coerce")
    df2 = df2.dropna(subset=["date"])
    if df2.empty:
        return _empty
    df2["month"] = df2["date"].dt.to_period("M").astype(str)
    g = df2.groupby(["month","flow"])["amount"].sum().unstack(fill_value=0).reset_index()
    g.columns.name = None
    if "Cash In"  not in g: g["Cash In"]  = 0
    if "Cash Out" not in g: g["Cash Out"] = 0
    g["saldo"] = g["Cash In"] - g["Cash Out"]
    return g.rename(columns={"Cash In":"cash_in","Cash Out":"cash_out"})