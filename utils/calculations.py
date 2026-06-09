# utils/calculations.py
import math
import pandas as pd
from datetime import date, timedelta
from config.settings import (
    LIFESTYLE_WARNING_THRESHOLD, LIFESTYLE_DANGER_THRESHOLD,
    DAILY_BUDGET_DEFAULT, RISK_BANDS, RISK_COLORS, RISK_EMOJI, PERSONALITY_PROFILES,
)


def calc_lifestyle_ratio(df_cashout: pd.DataFrame) -> dict:
    """Hitung rasio lifestyle dari DataFrame Cash Out saja."""
    empty = {"total":0,"esensial":0,"lifestyle":0,
             "lifestyle_pct":0.0,"esensial_pct":100.0,"status":"Aman"}
    if df_cashout is None or df_cashout.empty:
        return empty
    total     = df_cashout["amount"].sum()
    lifestyle = df_cashout[df_cashout["tipe"].str.contains("Lifestyle", na=False)]["amount"].sum()
    esensial  = total - lifestyle
    lp        = math.ceil(lifestyle / total * 100) if total > 0 else 0
    ep        = 100 - lp
    if lp <= LIFESTYLE_WARNING_THRESHOLD:
        status = "Aman"
    elif lp <= LIFESTYLE_DANGER_THRESHOLD:
        status = "Bahaya"
    else:
        status = "Kritis"
    return {"total":int(total),"esensial":int(esensial),"lifestyle":int(lifestyle),
            "lifestyle_pct":lp,"esensial_pct":ep,"status":status}


def calc_risk_score(df_cashout: pd.DataFrame, total_in: int = 0) -> dict:
    """
    Risk score 1-100 berbasis:
    - 50% → lifestyle ratio
    - 30% → pengeluaran vs pemasukan (bukan budget)
    - 20% → frekuensi lifestyle 7 hari terakhir
    Wajib ceil, dilarang floor.
    """
    safe = {"score":1,"band":"Aman","color":RISK_COLORS["Aman"],
            "emoji":RISK_EMOJI["Aman"],"comp1":0,"comp2":0,"comp3":0}
    if df_cashout is None or df_cashout.empty:
        return safe

    ratio = calc_lifestyle_ratio(df_cashout)
    lp    = ratio["lifestyle_pct"]

    # Komponen 1: lifestyle ratio (0-50)
    comp1 = math.ceil((lp / 100) * 50)

    # Komponen 2: pengeluaran vs pemasukan (0-30)
    # Jika belum ada pemasukan, pakai default 2.25jt sebagai referensi
    ref   = total_in if total_in > 0 else 2_250_000
    spend_ratio = ratio["total"] / ref if ref > 0 else 1
    comp2 = math.ceil(min(spend_ratio, 1.5) / 1.5 * 30)

    # Komponen 3: frekuensi lifestyle 7 hari (0-20)
    week_ago = pd.Timestamp(date.today() - timedelta(days=7))
    df2      = df_cashout.copy()
    df2["date"] = pd.to_datetime(df2["date"], errors="coerce")
    recent   = df2[df2["date"] >= week_ago]
    ls_tx    = recent[recent["tipe"].str.contains("Lifestyle", na=False)]
    comp3    = math.ceil(min(len(ls_tx) / 10, 1.0) * 20)

    score = math.ceil(min(max(comp1 + comp2 + comp3, 1), 100))
    band  = next((b for b, (lo, hi) in RISK_BANDS.items() if lo <= score <= hi), "Aman")
    return {"score":score,"band":band,"color":RISK_COLORS[band],
            "emoji":RISK_EMOJI[band],"comp1":comp1,"comp2":comp2,"comp3":comp3}


def classify_personality(lifestyle_pct: float) -> dict:
    for label, p in PERSONALITY_PROFILES.items():
        lo, hi = p["range"]
        if lo <= lifestyle_pct <= hi:
            return {"label": label, **p}
    return {"label": "Lifestyle Addict", **PERSONALITY_PROFILES["Lifestyle Addict"]}


def forecast_dana(df_all: pd.DataFrame, forecast_days: int = 14) -> dict:
    """
    Forecast saldo harian: kumulatif (Cash In - Cash Out).
    """
    empty = {"dates":[],"actuals":[],"forecast_dates":[],"forecast_vals":[],
             "depletion_date":None,"days_left":None,"avg_daily_out":0,"last_balance":0}
    if df_all is None or df_all.empty:
        return empty

    df = df_all.copy()
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df = df.dropna(subset=["date"])
    if df.empty:
        return empty

    # Hitung net harian: Cash In positif, Cash Out negatif
    df["net"] = df.apply(
        lambda r: int(r["amount"]) if r["flow"] == "Cash In" else -int(r["amount"]), axis=1
    )
    daily_net = df.groupby(df["date"].dt.date)["net"].sum().reset_index()
    daily_net.columns = ["date","net"]
    daily_net["date"]    = pd.to_datetime(daily_net["date"])
    daily_net            = daily_net.sort_values("date")
    daily_net["balance"] = daily_net["net"].cumsum()

    if len(daily_net) < 1:
        return empty

    # Rata-rata pengeluaran bersih 7 hari terakhir (pakai negatif → rata-rata burn)
    last_7_net = daily_net.tail(7)["net"].mean()
    last_bal   = daily_net["balance"].iloc[-1]
    last_date  = daily_net["date"].iloc[-1]

    forecast_dates, forecast_vals = [], []
    dep_date, days_left = None, None
    bal = float(last_bal)
    for i in range(1, forecast_days + 1):
        bal += last_7_net   # last_7_net sudah net (bisa negatif)
        fd   = last_date + timedelta(days=i)
        forecast_dates.append(fd)
        forecast_vals.append(bal)
        if bal <= 0 and dep_date is None:
            dep_date  = fd
            days_left = i

    # Rata-rata pengeluaran harian (Cash Out saja)
    daily_out = df[df["flow"] == "Cash Out"].groupby(
        df["date"].dt.date)["amount"].sum()
    avg_out = int(daily_out.tail(7).mean()) if not daily_out.empty else 0

    return {
        "dates":          daily_net["date"].tolist(),
        "actuals":        daily_net["balance"].tolist(),
        "forecast_dates": forecast_dates,
        "forecast_vals":  forecast_vals,
        "depletion_date": dep_date,
        "days_left":      days_left,
        "avg_daily_out":  avg_out,
        "last_balance":   int(last_bal),
    }


def calc_streak(df_input: pd.DataFrame, daily_limit: float = DAILY_BUDGET_DEFAULT) -> int:
    """
    Hari berturut-turut pengeluaran harian < daily_limit.
    Terima dua format:
    - df_all (punya kolom flow, amount) -> filter Cash Out dulu
    - daily_totals (punya kolom date, total) -> pakai kolom total langsung
    """
    if df_input is None or df_input.empty:
        return 0
    df = df_input.copy()
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df = df.dropna(subset=["date"])
    if df.empty:
        return 0

    # Format daily_totals: sudah punya kolom total (pengeluaran per hari)
    if "total" in df.columns and "flow" not in df.columns:
        daily = df.set_index("date")["total"].sort_index(ascending=False)
    # Format df_all: punya kolom flow & amount
    elif "flow" in df.columns:
        df_out = df[df["flow"] == "Cash Out"]
        if df_out.empty:
            return 0
        daily = df_out.groupby(df_out["date"].dt.date)["amount"].sum().sort_index(ascending=False)
    else:
        # Fallback: pakai amount langsung
        daily = df.groupby(df["date"].dt.date)["amount"].sum().sort_index(ascending=False)

    streak = 0
    for val in daily:
        if val <= daily_limit:
            streak += 1
        else:
            break
    return streak


def calc_lifestyle_inflation_cost(amount_per_week: int, years: int = 4,
                                   inflation_rate: float = 0.05) -> dict:
    w = 52
    nominal   = math.ceil(amount_per_week * w * years)
    inflated  = math.ceil(sum(amount_per_week * w * ((1+inflation_rate)**y) for y in range(1, years+1)))
    opp_cost  = math.ceil(inflated * 0.08 * years)
    per_year  = math.ceil(amount_per_week * w)
    return {"nominal":nominal,"inflated":inflated,"opportunity_cost":opp_cost,"per_year":per_year}


def evaluate_badges(df: pd.DataFrame, daily_budget: float, daily_totals: pd.DataFrame = None) -> list:
    """
    Evaluasi kondisi badge yang terpenuhi.
    Kompatibel dengan model Cash In / Cash Out.
    Returns list of badge IDs yang earned.
    """
    from config.settings import BADGES
    earned = []
    if df is None or df.empty:
        return earned

    df2 = df.copy()
    df2["date"] = pd.to_datetime(df2["date"], errors="coerce")
    df2 = df2.dropna(subset=["date"])

    # Hanya Cash Out untuk analisis pengeluaran
    df_out = df2[df2["flow"] == "Cash Out"] if "flow" in df2.columns else df2

    # Anti Kafe: 0 transaksi kopi 7 hari terakhir
    week_ago = pd.Timestamp(date.today() - timedelta(days=7))
    recent   = df_out[df_out["date"] >= week_ago]
    if len(recent[recent["kategori"].str.contains("Kopi", na=False)]) == 0:
        earned.append("anti_kafe")

    # Raja Kantin: 80%+ makan di kantin
    makan_all   = df_out[df_out["kategori"].str.contains("Makan", na=False)]
    esensial_t  = df_out[df_out["tipe"].str.contains("Esensial", na=False)]["amount"].sum()
    kantin_t    = makan_all["amount"].sum()
    if esensial_t > 0 and (kantin_t / esensial_t) >= 0.8:
        earned.append("raja_kantin")

    # Investasi Diri: Fotokopi > Streaming
    fotokopi  = df_out[df_out["kategori"].str.contains("Fotokopi", na=False)]["amount"].sum()
    streaming = df_out[df_out["kategori"].str.contains("Streaming", na=False)]["amount"].sum()
    if fotokopi > streaming:
        earned.append("investasi_diri")

    # Hemat Streak: 5 hari berturut di bawah daily_budget
    if calc_streak(df2, daily_budget) >= 5:
        earned.append("hemat_streak")

    # Frugal Champion: lifestyle ratio < 20%
    ratio = calc_lifestyle_ratio(df_out)
    if ratio["lifestyle_pct"] < 20:
        earned.append("frugal_champion")

    # Surplus Hunter: saldo positif (ada Cash In)
    if "flow" in df2.columns:
        total_in  = df2[df2["flow"]=="Cash In"]["amount"].sum()
        total_out = df2[df2["flow"]=="Cash Out"]["amount"].sum()
        if total_in > total_out and total_in > 0:
            earned.append("surplus_hunter")

    return earned