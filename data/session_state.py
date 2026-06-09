# data/session_state.py
import streamlit as st
import pandas as pd
from config.settings import CHALLENGES


def _empty_df() -> pd.DataFrame:
    return pd.DataFrame(columns=["date","flow","tipe","kategori","amount","notes"])


def _use_gsheets() -> bool:
    try:
        from utils.gsheets import is_gsheets_available
        return is_gsheets_available()
    except Exception:
        return False


def init_session_state():
    if "transactions" not in st.session_state:
        if _use_gsheets():
            try:
                from utils.gsheets import load_transactions
                st.session_state.transactions     = load_transactions()
                st.session_state._gsheets_enabled = True
            except Exception:
                st.session_state.transactions     = _empty_df()
                st.session_state._gsheets_enabled = False
        else:
            st.session_state.transactions     = _empty_df()
            st.session_state._gsheets_enabled = False

    if "_gsheets_enabled"  not in st.session_state: st.session_state._gsheets_enabled  = False
    if "joined_challenges" not in st.session_state: st.session_state.joined_challenges  = set()
    if "unlocked_badges"   not in st.session_state: st.session_state.unlocked_badges    = set()
    if "user_points"       not in st.session_state: st.session_state.user_points        = 0
    if "streak_days"       not in st.session_state: st.session_state.streak_days        = 0
    if "form_submitted"    not in st.session_state: st.session_state.form_submitted     = False
    if "active_tab"        not in st.session_state: st.session_state.active_tab         = 0


def add_transaction(date, flow: str, tipe: str, kategori: str, amount: int, notes: str):
    new_row = {"date":pd.Timestamp(date),"flow":flow,"tipe":tipe,
               "kategori":kategori,"amount":amount,"notes":notes}
    if st.session_state.get("_gsheets_enabled", False):
        try:
            from utils.gsheets import save_transaction
            save_transaction(new_row)
        except Exception as e:
            st.warning(f"⚠️ GSheets error: {e}")
    st.session_state.transactions = pd.concat(
        [pd.DataFrame([new_row]), st.session_state.transactions], ignore_index=True
    )


def refresh_from_gsheets():
    if st.session_state.get("_gsheets_enabled", False):
        try:
            from utils.gsheets import load_transactions
            st.session_state.transactions = load_transactions()
        except Exception as e:
            st.warning(f"⚠️ Gagal refresh: {e}")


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
    if df.empty: return df
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df = df.dropna(subset=["date"])
    if df.empty: return df
    now = pd.Timestamp(date.today())
    return df[(df["date"].dt.year==now.year) & (df["date"].dt.month==now.month)]


def get_cashout_this_month():
    df = get_transactions_this_month()
    if df.empty: return df
    return df[df["flow"] == "Cash Out"]


def get_summary() -> dict:
    df = st.session_state.transactions.copy()
    if df.empty:
        return {"total_in":0,"total_out":0,"saldo":0,"esensial":0,"lifestyle":0}
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    total_in  = df[df["flow"]=="Cash In"]["amount"].sum()
    total_out = df[df["flow"]=="Cash Out"]["amount"].sum()
    esensial  = df[df["tipe"].str.contains("Esensial",  na=False)]["amount"].sum()
    lifestyle = df[df["tipe"].str.contains("Lifestyle", na=False)]["amount"].sum()
    return {"total_in":int(total_in),"total_out":int(total_out),
            "saldo":int(total_in-total_out),"esensial":int(esensial),"lifestyle":int(lifestyle)}