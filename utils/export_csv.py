# utils/export_csv.py
import io
import pandas as pd
from datetime import datetime


def generate_csv(df: pd.DataFrame) -> str:
    """
    Export DataFrame ke CSV bersih tanpa baris komentar #.
    Langsung bisa dibuka Excel / dibaca pd.read_csv() tanpa parameter tambahan.
    """
    if df.empty:
        out = pd.DataFrame(columns=[
            "date","tipe","tipe_encoded","kategori",
            "amount","notes","is_lifestyle",
            "day_of_week","week_of_month","month","year"
        ])
        return out.to_csv(index=False)

    df2 = df.copy()
    df2["date"]         = pd.to_datetime(df2["date"])
    df2["date_str"]     = df2["date"].dt.strftime("%Y-%m-%d")
    df2["tipe_encoded"] = df2["tipe"].apply(lambda x: 1 if "Lifestyle" in str(x) else 0)
    df2["is_lifestyle"] = df2["tipe_encoded"].astype(bool)
    df2["day_of_week"]  = df2["date"].dt.dayofweek   # 0=Sen
    df2["week_of_month"]= df2["date"].dt.day.apply(lambda d: (d - 1) // 7 + 1)
    df2["month"]        = df2["date"].dt.month
    df2["year"]         = df2["date"].dt.year

    out = df2[[
        "date_str","tipe","tipe_encoded","kategori",
        "amount","notes","is_lifestyle",
        "day_of_week","week_of_month","month","year"
    ]].rename(columns={"date_str": "date"})

    return out.to_csv(index=False)


def generate_summary_csv(df: pd.DataFrame) -> str:
    """Ringkasan bulanan per kategori."""
    if df.empty:
        return "month,tipe,kategori,total_amount,tx_count,avg_amount\n"

    df2 = df.copy()
    df2["date"]  = pd.to_datetime(df2["date"])
    df2["month"] = df2["date"].dt.to_period("M").astype(str)

    summary = (
        df2.groupby(["month","tipe","kategori"])["amount"]
        .agg(total_amount="sum", tx_count="count", avg_amount="mean")
        .reset_index()
    )
    summary["avg_amount"] = summary["avg_amount"].round(0).astype(int)
    return summary.to_csv(index=False)