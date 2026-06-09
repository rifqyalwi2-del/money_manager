# components/audit_table.py
import streamlit as st
import pandas as pd
from datetime import datetime
from utils.export_pdf import generate_audit_pdf
from utils.export_csv import generate_csv, generate_summary_csv
from utils.export_excel import generate_excel

def _fmt(n): return f"Rp {int(n):,}".replace(",",".")

def _sec(t):
    st.markdown(
        f"<div style='font-size:11px;font-weight:700;letter-spacing:2px;"
        f"text-transform:uppercase;color:#10B981;padding-bottom:10px;"
        f"border-bottom:1px solid #1E2433;margin-bottom:16px;'>{t}</div>",
        unsafe_allow_html=True)

def render_audit_table(df, risk_data, ratio_data, personality, monthly_budget, show_all=False):
    _sec("🗂️ Riwayat Transaksi")

    df2 = df.copy()
    if not df2.empty:
        df2["date"] = pd.to_datetime(df2["date"], errors="coerce")
        df2 = df2.dropna(subset=["date"])

    # ── Filters
    c1, c2, c3 = st.columns([1, 1, 2])
    with c1:
        months = ["Semua"] if df2.empty else (
            ["Semua"] + sorted(df2["date"].dt.to_period("M").astype(str).unique().tolist(), reverse=True))
        sel_m = st.selectbox("Bulan", months, key="at_month")
    with c2:
        sel_t = st.selectbox("Tipe", ["Semua","Esensial","Lifestyle"], key="at_tipe")

    filtered = df2.copy()
    if not filtered.empty:
        if sel_m != "Semua":
            filtered = filtered[filtered["date"].dt.to_period("M").astype(str) == sel_m]
        if sel_t != "Semua":
            filtered = filtered[filtered["tipe"].str.contains(sel_t, na=False)]

    # ── Summary metrics
    total_e = filtered[filtered["tipe"].str.contains("Esensial",na=False)]["amount"].sum() if not filtered.empty else 0
    total_l = filtered[filtered["tipe"].str.contains("Lifestyle",na=False)]["amount"].sum() if not filtered.empty else 0
    sc1, sc2, sc3 = st.columns(3)
    sc1.metric("Transaksi", len(filtered))
    sc2.metric("Esensial", _fmt(total_e))
    sc3.metric("Lifestyle", _fmt(total_l))
    st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)

    # ── Table
    if filtered.empty:
        st.markdown(
            "<div style='background:#1A1F2E;border:1px solid #252D3F;border-radius:14px;"
            "padding:40px;text-align:center;color:#475569;font-size:14px;'>"
            "📭 Belum ada transaksi.<br>"
            "<span style='font-size:12px;'>Tambahkan pengeluaran di tab "
            "<b style='color:#10B981;'>Input & Risk</b>.</span></div>",
            unsafe_allow_html=True)
    else:
        disp = filtered.head(50).copy()
        disp["date_str"] = disp["date"].dt.strftime("%d %b %Y")
        rows_html = ""
        for i, (_, row) in enumerate(disp.iterrows()):
            is_l  = "Lifestyle" in str(row.get("tipe",""))
            bg    = "#1A1F2E" if i%2==0 else "#151820"
            badge = (
                "<span style='background:#1C1500;color:#FBBF24;padding:2px 10px;"
                "border-radius:99px;font-size:10px;font-weight:700;'>Lifestyle</span>"
                if is_l else
                "<span style='background:#0D2A1F;color:#34D399;padding:2px 10px;"
                "border-radius:99px;font-size:10px;font-weight:700;'>Esensial</span>"
            )
            amt_c = "#EF4444" if is_l else "#10B981"
            rows_html += (
                f"<tr style='background:{bg};border-bottom:1px solid #1E2433;'>"
                f"<td style='padding:10px 14px;color:#64748B;font-size:12px;white-space:nowrap;'>{row['date_str']}</td>"
                f"<td style='padding:10px 14px;'>{badge}</td>"
                f"<td style='padding:10px 14px;color:#E2E8F0;font-size:12px;'>{str(row.get('kategori',''))[:45]}</td>"
                f"<td style='padding:10px 14px;text-align:right;font-family:JetBrains Mono,monospace;"
                f"font-size:13px;font-weight:600;color:{amt_c};white-space:nowrap;'>{_fmt(row.get('amount',0))}</td>"
                f"<td style='padding:10px 14px;color:#475569;font-size:11px;'>{str(row.get('notes',''))[:30] or '-'}</td>"
                "</tr>"
            )
        st.markdown(
            "<div style='background:#1A1F2E;border:1px solid #252D3F;"
            "border-radius:14px;overflow:hidden;margin-bottom:12px;'>"
            "<div style='overflow-x:auto;'>"
            "<table style='width:100%;border-collapse:collapse;"
            "font-family:Plus Jakarta Sans,sans-serif;min-width:600px;'>"
            "<thead><tr style='background:#151820;border-bottom:2px solid #252D3F;'>"
            "<th style='padding:11px 14px;text-align:left;font-size:10px;"
            "letter-spacing:1.5px;text-transform:uppercase;color:#475569;'>Tanggal</th>"
            "<th style='padding:11px 14px;text-align:left;font-size:10px;"
            "letter-spacing:1.5px;text-transform:uppercase;color:#475569;'>Tipe</th>"
            "<th style='padding:11px 14px;text-align:left;font-size:10px;"
            "letter-spacing:1.5px;text-transform:uppercase;color:#475569;'>Kategori</th>"
            "<th style='padding:11px 14px;text-align:right;font-size:10px;"
            "letter-spacing:1.5px;text-transform:uppercase;color:#475569;'>Jumlah</th>"
            "<th style='padding:11px 14px;text-align:left;font-size:10px;"
            "letter-spacing:1.5px;text-transform:uppercase;color:#475569;'>Catatan</th>"
            f"</tr></thead><tbody>{rows_html}</tbody></table></div></div>",
            unsafe_allow_html=True)
        if len(filtered) > 50:
            st.caption(f"Menampilkan 50 dari {len(filtered)} transaksi.")

    # ════════════════════════════════════════
    #  EXPORT SECTION
    # ════════════════════════════════════════
    st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)
    _sec("📥 Export & Audit")

    col_pdf, col_excel, col_csv = st.columns(3, gap="medium")

    # ── PDF
    with col_pdf:
        st.markdown(
            "<div style='background:#0D1325;border:1px solid #1E3A5F;"
            "border-radius:12px;padding:14px 16px;margin-bottom:10px;'>"
            "<div style='font-size:13px;font-weight:700;color:#60A5FA;'>📄 Laporan Audit PDF</div>"
            "<div style='font-size:11px;color:#475569;margin-top:4px;line-height:1.5;'>"
            "Ringkasan risiko, detail transaksi, dan rekomendasi aksi. Siap cetak.</div></div>",
            unsafe_allow_html=True)
        try:
            pdf_bytes = generate_audit_pdf(
                df=filtered, risk_data=risk_data, ratio_data=ratio_data,
                personality=personality, monthly_budget=monthly_budget)
            st.download_button(
                label="🖨️  Cetak Laporan (PDF)",
                data=pdf_bytes,
                file_name=f"audit_upebalinflasi_{datetime.now().strftime('%Y%m%d_%H%M')}.pdf",
                mime="application/pdf", use_container_width=True)
        except Exception as e:
            st.error(f"Gagal generate PDF: {e}")

    # ── EXCEL (baru, profesional)
    with col_excel:
        st.markdown(
            "<div style='background:#0D2A1F;border:1px solid #065F46;"
            "border-radius:12px;padding:14px 16px;margin-bottom:10px;'>"
            "<div style='font-size:13px;font-weight:700;color:#34D399;'>📊 Excel Profesional</div>"
            "<div style='font-size:11px;color:#475569;margin-top:4px;line-height:1.5;'>"
            "3 sheet: Transaksi berwarna, Ringkasan Bulanan, dan Dashboard KPI. "
            "Langsung buka di Excel/Google Sheets.</div></div>",
            unsafe_allow_html=True)
        try:
            excel_bytes = generate_excel(filtered, ratio_data, risk_data)
            st.download_button(
                label="⬇️  Unduh Excel (.xlsx)",
                data=excel_bytes,
                file_name=f"upebalinflasi_{datetime.now().strftime('%Y%m%d_%H%M')}.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                use_container_width=True)
        except Exception as e:
            st.error(f"Gagal generate Excel: {e}")

    # ── CSV (tetap tersedia untuk Pandas/ML)
    with col_csv:
        st.markdown(
            "<div style='background:#151820;border:1px solid #252D3F;"
            "border-radius:12px;padding:14px 16px;margin-bottom:10px;'>"
            "<div style='font-size:13px;font-weight:700;color:#94A3B8;'>🔬 Raw CSV (ML-ready)</div>"
            "<div style='font-size:11px;color:#475569;margin-top:4px;line-height:1.5;'>"
            "Kolom siap pakai: tipe_encoded, day_of_week, week_of_month."
            " Langsung <code style='color:#10B981;'>pd.read_csv()</code>.</div></div>",
            unsafe_allow_html=True)
        csv_str = generate_csv(filtered)
        st.download_button(
            label="⬇️  Unduh Data CSV",
            data=csv_str.encode("utf-8"),
            file_name=f"data_upebalinflasi_{datetime.now().strftime('%Y%m%d_%H%M')}.csv",
            mime="text/csv", use_container_width=True)
        st.markdown(
            "<div style='font-size:10px;color:#475569;margin-top:6px;padding:6px 10px;"
            "background:#0F1117;border-radius:8px;border:1px solid #1E2433;line-height:1.7;'>"
            "📌 Format terstruktur, siap dieksplorasi menggunakan "
            "<code style='background:#0D2A1F;color:#34D399;padding:1px 5px;"
            "border-radius:4px;font-size:10px;'>Pandas DataFrame</code> atau "
            "<code style='background:#0D2A1F;color:#34D399;padding:1px 5px;"
            "border-radius:4px;font-size:10px;'>Scikit-learn</code>.</div>",
            unsafe_allow_html=True)

    with st.expander("📁 Unduh Ringkasan Bulanan (CSV)"):
        summary_csv = generate_summary_csv(df)
        st.download_button(
            label="⬇️  Unduh Ringkasan Bulanan",
            data=summary_csv.encode("utf-8"),
            file_name=f"ringkasan_{datetime.now().strftime('%Y%m%d')}.csv",
            mime="text/csv", use_container_width=True)