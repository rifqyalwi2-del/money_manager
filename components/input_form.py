# components/input_form.py
import streamlit as st
from datetime import date
from config.settings import (
    KATEGORI_PEMASUKAN, KATEGORI_ESENSIAL, KATEGORI_LIFESTYLE,
    TIPE_CASH_IN, TIPE_ESENSIAL, TIPE_LIFESTYLE,
)
from data.session_state import add_transaction

def _fmt(n): return f"Rp {int(n):,}".replace(",",".")

def _sec(t):
    st.markdown(
        f"<div style='font-size:11px;font-weight:700;letter-spacing:2px;"
        f"text-transform:uppercase;color:#10B981;padding-bottom:10px;"
        f"border-bottom:1px solid #1E2433;margin-bottom:16px;'>{t}</div>",
        unsafe_allow_html=True)

def render_input_form():
    _sec("⚡ Catat Transaksi")

    # ── Flow: Cash In vs Cash Out
    flow = st.radio(
        "Jenis Transaksi",
        ["💰 Cash In (Pemasukan)", "💸 Cash Out (Pengeluaran)"],
        key="form_flow",
        horizontal=True,
    )
    is_in = flow.startswith("💰")

    # ── Amount + Date
    col_amt, col_date = st.columns([1.5, 1])
    with col_amt:
        amount = st.number_input(
            "Jumlah (Rp)", min_value=0, step=1_000,
            value=100_000 if is_in else 15_000,
            key="form_amount",
        )
    with col_date:
        tx_date = st.date_input("Tanggal", value=date.today(), key="form_date")

    # ── Tipe & Kategori
    if is_in:
        tipe     = TIPE_CASH_IN
        kategori = st.selectbox(
            "Sumber Pemasukan",
            KATEGORI_PEMASUKAN,
            key="form_kat_in",
        )

    else:
        sub_tipe = st.radio(
            "Tipe Pengeluaran",
            ["Kebutuhan Pokok (Esensial)", "Lifestyle (Non-Esensial)"],
            key="form_sub_tipe",
            horizontal=True,
        )
        is_lifestyle = "Lifestyle" in sub_tipe

        if is_lifestyle:
            tipe = TIPE_LIFESTYLE
            # Tampilkan daftar kategori lifestyle sebagai selectbox baru
            # Gunakan key unik yang berbeda dari esensial
            st.markdown(
                "<div style='font-size:11px;font-weight:700;letter-spacing:1px;"
                "text-transform:uppercase;color:#475569;margin-bottom:4px;'>Kategori Lifestyle</div>",
                unsafe_allow_html=True,
            )
            # Render native selectbox dengan label tersembunyi
            kat_idx = st.selectbox(
                "Pilih kategori lifestyle",
                options=list(range(len(KATEGORI_LIFESTYLE))),
                format_func=lambda i: KATEGORI_LIFESTYLE[i],
                key="form_kat_lifestyle_idx",
                label_visibility="collapsed",
            )
            kategori = KATEGORI_LIFESTYLE[kat_idx]

            # Preview kategori terpilih
            st.markdown(
                f"<div style='background:#1C1500;border:1px solid #F59E0B44;"
                f"border-radius:8px;padding:8px 14px;font-size:12px;"
                f"color:#FCD34D;margin-top:4px;'>"
                f"🏷️ <b>{kategori}</b></div>",
                unsafe_allow_html=True,
            )
        else:
            tipe = TIPE_ESENSIAL
            st.markdown(
                "<div style='font-size:11px;font-weight:700;letter-spacing:1px;"
                "text-transform:uppercase;color:#475569;margin-bottom:4px;'>Kategori Esensial</div>",
                unsafe_allow_html=True,
            )
            kat_idx = st.selectbox(
                "Pilih kategori esensial",
                options=list(range(len(KATEGORI_ESENSIAL))),
                format_func=lambda i: KATEGORI_ESENSIAL[i],
                key="form_kat_esensial_idx",
                label_visibility="collapsed",
            )
            kategori = KATEGORI_ESENSIAL[kat_idx]

            st.markdown(
                f"<div style='background:#0D2A1F;border:1px solid #10B98144;"
                f"border-radius:8px;padding:8px 14px;font-size:12px;"
                f"color:#34D399;margin-top:4px;'>"
                f"🏷️ <b>{kategori}</b></div>",
                unsafe_allow_html=True,
            )

    notes = st.text_input(
        "Catatan (opsional)",
        placeholder="Contoh: Uang saku bulan Juni..." if is_in else "Contoh: Nasi ayam kantin...",
        key="form_notes",
    )

    # ── Submit button
    btn_label = "➕  Tambah Pemasukan" if is_in else "➕  Tambah Pengeluaran"

    if st.button(btn_label, use_container_width=True, key="form_submit"):
        if amount <= 0:
            st.error("⚠️ Jumlah harus lebih dari Rp 0.")
        else:
            add_transaction(
                date=tx_date,
                flow="Cash In" if is_in else "Cash Out",
                tipe=tipe,
                kategori=kategori,
                amount=int(amount),
                notes=notes.strip(),
            )
            icon = "✅" if is_in else "📝"
            st.success(
                f"{icon} **{_fmt(amount)}** berhasil dicatat sebagai "
                f"{'pemasukan' if is_in else 'pengeluaran'} — {kategori}!"
            )
            st.rerun()

    # Tips lifestyle
    if not is_in and "Lifestyle" in tipe:
        st.markdown(
            "<div style='background:#1C1500;border:1px solid #F59E0B33;"
            "border-left:3px solid #F59E0B;border-radius:10px;"
            "padding:10px 14px;font-size:12px;color:#FCD34D;margin-top:8px;line-height:1.6;'>"
            "💡 <b>Tips:</b> Pengeluaran lifestyle langsung berkontribusi pada kenaikan Risk Score-mu."
            "</div>",
            unsafe_allow_html=True,
        )