# data/session_state.py
import streamlit as st
import pandas as pd
from config.settings import CHALLENGES


def _empty_df() -> pd.DataFrame:
    return pd.DataFrame(columns=["date","flow","tipe","kategori","amount","notes"])


def init_session_state():
    if "transactions" not in st.session_state:
        st.session_state.transactions = _empty_df()
    if "joined_challenges" not in st.session_state:
        st.session_state.joined_challenges = set()
    if "unlocked_badges" not in st.session_state:
        st.session_state.unlocked_badges = set()
    if "user_points" not in st.session_state:
        st.session_state.user_points = 0
    if "streak_days" not in st.session_state:
        st.session_state.streak_days = 0
    if "form_submitted" not in st.session_state:
        st.session_state.form_submitted = False
    if "active_tab" not in st.session_state:
        st.session_state.active_tab = 0


def add_transaction(date, flow: str, tipe: str, kategori: str, amount: int, notes: str):
    """
    flow   : 'Cash In' atau 'Cash Out'
    tipe   : sub-tipe (Pemasukan / Esensial / Lifestyle)
    """
    new_row = pd.DataFrame([{
        "date":     pd.Timestamp(date),
        "flow":     flow,
        "tipe":     tipe,
        "kategori": kategori,
        "amount":   amount,
        "notes":    notes,
    }])
    st.session_state.transactions = pd.concat(
        [new_row, st.session_state.transactions], ignore_index=True
    )


def join_challenge(challenge_id: str):
    if challenge_id not in st.session_state.joined_challenges:
        st.session_state.joined_challenges.add(challenge_id)
        st.session_state.user_points += 10


def unlock_badge(badge_id: str, points: int = 20):
    if badge_id not in st.session_state.unlocked_badges:
        st.session_state.unlocked_badges.add(badge_id)
        st.session_state.user_points += points


def get_transactions_this_month():
    from datetime import date
    df = st.session_state.transactions.copy()
    if df.empty:
        return df
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df = df.dropna(subset=["date"])
    if df.empty:
        return df
    now = pd.Timestamp(date.today())
    return df[(df["date"].dt.year == now.year) & (df["date"].dt.month == now.month)]


def get_cashout_this_month():
    """Hanya transaksi Cash Out bulan ini (untuk risk calc)."""
    df = get_transactions_this_month()
    if df.empty:
        return df
    return df[df["flow"] == "Cash Out"]


def get_summary() -> dict:
    """Hitung total pemasukan, pengeluaran, dan saldo."""
    df = st.session_state.transactions.copy()
    if df.empty:
        return {"total_in": 0, "total_out": 0, "saldo": 0,
                "esensial": 0, "lifestyle": 0}
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    total_in  = df[df["flow"] == "Cash In"]["amount"].sum()
    total_out = df[df["flow"] == "Cash Out"]["amount"].sum()
    esensial  = df[df["tipe"].str.contains("Esensial", na=False)]["amount"].sum()
    lifestyle = df[df["tipe"].str.contains("Lifestyle", na=False)]["amount"].sum()
    return {
        "total_in":  int(total_in),
        "total_out": int(total_out),
        "saldo":     int(total_in - total_out),
        "esensial":  int(esensial),
        "lifestyle": int(lifestyle),
    }