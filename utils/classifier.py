# utils/classifier.py
# ─────────────────────────────────────────────────────────
#  Spending Personality Classifier
# ─────────────────────────────────────────────────────────

import math
import pandas as pd
import numpy as np
from datetime import date, timedelta

from config.settings import PERSONALITY_PROFILES, DAILY_BUDGET_DEFAULT


def classify_personality(lifestyle_pct: float) -> dict:
    """
    Klasifikasi profil kepribadian berdasarkan lifestyle_pct (sudah di-ceil).
    Returns dict profile lengkap.
    """
    for label, profile in PERSONALITY_PROFILES.items():
        lo, hi = profile["range"]
        if lo <= lifestyle_pct <= hi:
            return {"label": label, **profile}
    return {"label": "Lifestyle Addict", **PERSONALITY_PROFILES["Lifestyle Addict"]}


def get_spending_insights(df: pd.DataFrame) -> list[dict]:
    """
    Hasilkan list insight otomatis berdasarkan pola transaksi.
    Returns list of {type, message, icon} dicts.
    """
    insights = []

    if df is None or df.empty:
        return insights

    # Pastikan date sudah datetime sebelum pakai .dt accessor
    df = df.copy()
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df = df.dropna(subset=["date"])
    if df.empty:
        return insights

    # ── Top kategori lifestyle
    lifestyle_df = df[df["tipe"].str.contains("Lifestyle", na=False)]
    if not lifestyle_df.empty:
        top_cat   = lifestyle_df.groupby("kategori")["amount"].sum().idxmax()
        top_amt   = lifestyle_df.groupby("kategori")["amount"].sum().max()
        insights.append({
            "type":    "warning",
            "icon":    "⚠️",
            "message": f"Pengeluaran lifestyle terbesar kamu: **{top_cat}** "
                       f"(Rp {top_amt:,.0f}). Coba kurangi frekuensinya!".replace(",", "."),
        })

    # ── Hari paling boros
    daily = df.groupby(df["date"].dt.day_name())["amount"].sum()
    if not daily.empty:
        worst_day = daily.idxmax()
        insights.append({
            "type":    "info",
            "icon":    "📅",
            "message": f"Kamu paling boros di hari **{worst_day}**. "
                       "Pertimbangkan untuk merencanakan pengeluaran lebih ketat di hari tersebut.",
        })

    # ── Tren minggu terakhir vs minggu sebelumnya
    today       = pd.Timestamp(date.today())
    week_ago    = today - timedelta(days=7)
    two_week    = today - timedelta(days=14)
    this_week   = df[df["date"] >= week_ago]["amount"].sum()
    last_week   = df[(df["date"] >= two_week) & (df["date"] < week_ago)]["amount"].sum()

    if last_week > 0:
        pct_change = math.ceil(((this_week - last_week) / last_week) * 100)
        if pct_change > 10:
            insights.append({
                "type":    "danger",
                "icon":    "📈",
                "message": f"Pengeluaran minggu ini **naik {pct_change}%** "
                           "dibanding minggu lalu. Awas inflasi lifestyle!",
            })
        elif pct_change < -10:
            insights.append({
                "type":    "success",
                "icon":    "📉",
                "message": f"Keren! Pengeluaran minggu ini **turun {abs(pct_change)}%** "
                           "dibanding minggu lalu. Pertahankan!",
            })

    # ── Kopi alert
    kopi_df  = df[df["kategori"].str.contains("Kopi/Minuman", na=False)]
    kopi_amt = kopi_df["amount"].sum()
    kopi_cnt = len(kopi_df)
    if kopi_cnt >= 3:
        insights.append({
            "type":    "warning",
            "icon":    "☕",
            "message": f"Kamu sudah {kopi_cnt}x beli kopi/cafe "
                       f"(total Rp {kopi_amt:,.0f}). ".replace(",", ".") +
                       "Join **#FrugalCampus Challenge** untuk menghemat!",
        })

    # ── Streaming overload
    stream_df  = df[df["kategori"].str.contains("Streaming|Gaming", na=False)]
    stream_amt = stream_df["amount"].sum()
    if stream_amt > 100_000:
        insights.append({
            "type":    "info",
            "icon":    "🎮",
            "message": f"Pengeluaran streaming/games sebesar Rp {stream_amt:,.0f}. ".replace(",", ".") +
                       "Cek apakah ada langganan yang tidak kamu gunakan aktif.",
        })

    # ── Positive reinforcement
    esensial_pct = df[df["tipe"].str.contains("Esensial", na=False)]["amount"].sum()
    total        = df["amount"].sum()
    if total > 0 and (esensial_pct / total) >= 0.75:
        insights.append({
            "type":    "success",
            "icon":    "🏆",
            "message": "Lebih dari 75% pengeluaranmu adalah kebutuhan esensial. "
                       "Pola keuanganmu sangat sehat!",
        })

    return insights[:5]  # Maks 5 insight


def get_category_breakdown(df: pd.DataFrame) -> pd.DataFrame:
    """
    Return DataFrame: kategori, total, pct, tipe — untuk visualisasi.
    """
    if df.empty:
        return pd.DataFrame(columns=["kategori", "total", "pct", "tipe"])

    grouped = df.groupby(["kategori", "tipe"])["amount"].sum().reset_index()
    grouped.columns = ["kategori", "tipe", "total"]
    total_all = grouped["total"].sum()
    grouped["pct"] = (grouped["total"] / total_all * 100).round(1)
    return grouped.sort_values("total", ascending=False)