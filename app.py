# app.py — UPebalInflasi (Cash In / Cash Out model)
import streamlit as st

st.set_page_config(
    page_title="UPebalInflasi — Audit Risiko Inflasi Gaya Hidup",
    page_icon="💰", layout="wide", initial_sidebar_state="expanded",
)

import pandas as pd
from datetime import date

from config.settings import CAMPAIGN_TAG, DAILY_BUDGET_DEFAULT, CHALLENGES
from data.session_state import (
    init_session_state, get_transactions_this_month,
    get_cashout_this_month, get_summary,
)
from data.mock_data import get_daily_totals
from utils.calculations import (
    calc_lifestyle_ratio, calc_risk_score,
    forecast_dana, calc_streak, classify_personality,
)
from utils.classifier import get_spending_insights

init_session_state()

# ══════════════════════════════════════════════════════════
#  CSS
# ══════════════════════════════════════════════════════════
st.markdown("""<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700;800&family=JetBrains+Mono:wght@400;500;600&display=swap');
html, body, [class*="css"] { font-family: 'Plus Jakarta Sans', sans-serif !important; }
.stApp { background: #0F1117; color: #E2E8F0; }
[data-testid="stSidebar"] { background: #151820 !important; border-right: 1px solid #1E2433 !important; }
[data-testid="stSidebar"] * { color: #94A3B8 !important; }
[data-testid="stSidebar"] [data-testid="metric-container"] { background: #1A1F2E !important; border: 1px solid #252D3F !important; border-radius: 12px !important; padding: 12px !important; }
[data-testid="stSidebar"] [data-testid="stMetricValue"] { color: #10B981 !important; font-family: 'JetBrains Mono', monospace !important; font-size: 18px !important; }
[data-testid="stSidebar"] [data-testid="stMetricLabel"] { color: #475569 !important; font-size: 10px !important; text-transform: uppercase !important; letter-spacing: 1.5px !important; }
[data-testid="stSidebar"] .stProgress > div > div { background: #1E2433 !important; }
[data-testid="stSidebar"] .stProgress > div > div > div { background: #10B981 !important; }
[data-testid="stSidebar"] .stNumberInput > div > div > input { background: #1A1F2E !important; border: 1px solid #252D3F !important; color: #E2E8F0 !important; border-radius: 8px !important; font-family: 'JetBrains Mono', monospace !important; }
.stTabs [data-baseweb="tab-list"] { background: #1A1F2E; border-radius: 14px; padding: 5px; gap: 3px; border: 1px solid #252D3F; }
.stTabs [data-baseweb="tab"] { background: transparent; color: #475569; border-radius: 10px; font-family: 'Plus Jakarta Sans', sans-serif; font-weight: 600; font-size: 13px; padding: 9px 22px; border: none !important; }
.stTabs [aria-selected="true"] { background: linear-gradient(135deg, #059669, #0D9488) !important; color: #FFFFFF !important; }
.stButton > button { font-family: 'Plus Jakarta Sans', sans-serif !important; font-weight: 600 !important; border-radius: 10px !important; border: 1.5px solid #10B981 !important; color: #10B981 !important; background: transparent !important; font-size: 13px !important; transition: all 0.18s ease !important; }
.stButton > button:hover { background: #10B981 !important; color: #0F1117 !important; }
.stDownloadButton > button { font-family: 'Plus Jakarta Sans', sans-serif !important; font-weight: 700 !important; border-radius: 10px !important; font-size: 13px !important; }
.stTextInput > div > div > input, .stNumberInput > div > div > input, .stDateInput > div > div > input, .stTextArea > div > div > textarea { background: #1A1F2E !important; border: 1.5px solid #252D3F !important; border-radius: 10px !important; color: #E2E8F0 !important; font-family: 'Plus Jakarta Sans', sans-serif !important; font-size: 14px !important; }
.stSelectbox > div > div { background: #1A1F2E !important; border: 1.5px solid #252D3F !important; border-radius: 10px !important; color: #E2E8F0 !important; }
.stSelectbox label, .stNumberInput label, .stTextInput label, .stDateInput label, .stTextArea label, .stRadio > label { color: #475569 !important; font-size: 11px !important; font-weight: 700 !important; letter-spacing: 1px !important; text-transform: uppercase !important; }
.stRadio > div > label { background: #1A1F2E !important; border: 1.5px solid #252D3F !important; border-radius: 10px !important; padding: 8px 16px; font-size: 13px !important; text-transform: none !important; letter-spacing: 0 !important; font-weight: 500 !important; color: #64748B !important; }
.stRadio > div > label:has(input:checked) { background: #0D2A1F !important; border-color: #10B981 !important; color: #10B981 !important; }
div[data-testid="stExpander"] { background: #1A1F2E !important; border: 1px solid #252D3F !important; border-radius: 12px !important; }
[data-testid="metric-container"] { background: #1A1F2E; border: 1px solid #252D3F; border-radius: 14px; padding: 16px !important; }
[data-testid="stMetricValue"] { color: #10B981 !important; font-family: 'JetBrains Mono', monospace !important; }
.stProgress > div > div { background: #1E2433 !important; border-radius: 99px !important; }
.stProgress > div > div > div { background: linear-gradient(90deg, #059669, #10B981) !important; border-radius: 99px !important; }
#MainMenu, footer, header { visibility: hidden; }
</style>""", unsafe_allow_html=True)

# ── Computed data
df_all        = st.session_state.transactions.copy()
df_this_month = get_transactions_this_month()
df_cashout_m  = get_cashout_this_month()
daily_totals  = get_daily_totals(df_all)
summary       = get_summary()
ratio_data    = calc_lifestyle_ratio(df_cashout_m)
risk_data     = calc_risk_score(df_cashout_m, total_in=summary["total_in"])
personality   = classify_personality(ratio_data["lifestyle_pct"])
forecast      = forecast_dana(df_all)
insights      = get_spending_insights(df_all)
streak        = calc_streak(df_all, DAILY_BUDGET_DEFAULT)

def _fmt(n): return f"Rp {int(n):,}".replace(",",".")

_saldo_color = "#10B981" if summary["saldo"] >= 0 else "#EF4444"
_saldo_pct   = int(abs(summary["total_out"]) / summary["total_in"] * 100) if summary["total_in"] > 0 else 0

# ══════════════════════════════════════════════════════════
#  SIDEBAR — 100% native widgets
# ══════════════════════════════════════════════════════════
with st.sidebar:
    st.markdown("### 💰 UPebalInflasi")
    st.caption("Universitas Pertamina")
    st.divider()

    score = risk_data["score"]
    band  = risk_data["band"]

    c1, c2 = st.columns(2)
    c1.metric("Risk Score", f"{score}/100", delta=band)
    c2.metric("Lifestyle", f"{ratio_data['lifestyle_pct']}%",
              delta="⚠️ Tinggi" if ratio_data["lifestyle_pct"] > 30 else "✅ Aman",
              delta_color="inverse" if ratio_data["lifestyle_pct"] > 30 else "normal")

    st.metric("💵 Total Pemasukan", _fmt(summary["total_in"]))
    st.metric("💸 Total Pengeluaran", _fmt(summary["total_out"]))
    st.metric("🏦 Saldo", _fmt(summary["saldo"]),
              delta="Surplus" if summary["saldo"] >= 0 else "Defisit",
              delta_color="normal" if summary["saldo"] >= 0 else "inverse")

    if summary["total_in"] > 0:
        st.progress(min(_saldo_pct / 100, 1.0))
        st.caption(f"{_saldo_pct}% pemasukan terpakai")

    st.metric("🔥 Streak Hemat", f"{streak} hari")
    st.divider()

    joined = st.session_state.get("joined_challenges", set())
    active_ch = [c for c in CHALLENGES if c["active"]]
    if active_ch:
        st.caption("ACTIVE CHALLENGES")
        for ch in active_ch:
            st.caption(f"{'🟢' if ch['id'] in joined else '⚪'} {ch['hashtag']}")
    st.divider()

    # ── GSheets status + refresh
    gs_enabled = st.session_state.get('_gsheets_enabled', False)
    if gs_enabled:
        st.caption('☁️ Google Sheets: Terhubung')
        if st.button('🔄 Refresh Data', use_container_width=True, key='sidebar_refresh'):
            from data.session_state import refresh_from_gsheets
            refresh_from_gsheets()
            st.rerun()
    else:
        st.caption('💾 Mode: Lokal (sesi ini saja)')

    st.caption(f"Diperbarui: {pd.Timestamp.now().strftime('%d %b %Y %H:%M')}")

# ══════════════════════════════════════════════════════════
#  CAMPAIGN BANNER
# ══════════════════════════════════════════════════════════
st.markdown(
    "<div style='background:linear-gradient(135deg,#0D1B2A 0%,#1A2744 50%,#0D2137 100%);"
    "border-radius:20px;padding:30px 36px;margin-bottom:20px;"
    "border:1px solid #1E3A5F;position:relative;overflow:hidden;'>"
    "<div style='position:absolute;top:-60px;right:-60px;width:220px;height:220px;"
    "border-radius:50%;background:rgba(16,185,129,0.06);'></div>"
    "<div style='position:relative;z-index:1;'>"
    "<div style='display:inline-block;background:rgba(16,185,129,0.15);"
    "border:1.5px solid rgba(16,185,129,0.4);color:#34D399;font-size:11px;"
    "font-weight:700;letter-spacing:2.5px;padding:4px 14px;border-radius:99px;"
    f"margin-bottom:14px;text-transform:uppercase;'>{CAMPAIGN_TAG}  ·  UNIVERSITAS PERTAMINA</div>"
    "<h1 style='font-size:clamp(20px,3.5vw,30px);font-weight:800;color:#F1F5F9;"
    "margin:0 0 10px;line-height:1.2;'>"
    f"{CAMPAIGN_TAG}: Audit Risiko Inflasi Gaya Hidupmu</h1>"
    "<p style='font-size:14px;color:rgba(241,245,249,0.5);margin:0;max-width:520px;line-height:1.7;'>"
    "Catat pemasukan & pengeluaran, deteksi risiko inflasi gaya hidup, dan bergabung "
    "dengan gerakan hemat mahasiswa Pertamina.</p>"
    "<div style='display:flex;gap:24px;margin-top:18px;flex-wrap:wrap;'>"
    "<span style='font-size:12px;color:rgba(241,245,249,0.4);'>💰 <span style='color:rgba(241,245,249,0.7);font-weight:600;'>Cash In & Cash Out Tracker</span></span>"
    "<span style='font-size:12px;color:rgba(241,245,249,0.4);'>📊 <span style='color:rgba(241,245,249,0.7);font-weight:600;'>Real Saldo · Bukan Budget</span></span>"
    "<span style='font-size:12px;color:rgba(241,245,249,0.4);'>🔬 <span style='color:rgba(241,245,249,0.7);font-weight:600;'>Sains Aktuaria × Personal Finance</span></span>"
    "</div></div></div>",
    unsafe_allow_html=True,
)

# ══════════════════════════════════════════════════════════
#  HERO ROW — Risk Score + Saldo KPI cards
# ══════════════════════════════════════════════════════════
_sc = risk_data["score"]
_bd = risk_data["band"]
_cl = risk_data["color"]
_em = risk_data["emoji"]
_lp = ratio_data["lifestyle_pct"]
_bg = {"Aman":"#064E3B","Waspada":"#78350F","Bahaya":"#7F1D1D","Kritis":"#4C0519"}.get(_bd,"#1A1F2E")
_bc = {"Aman":"#10B981","Waspada":"#F59E0B","Bahaya":"#EF4444","Kritis":"#F43F5E"}.get(_bd,"#10B981")

_h1, _h2, _h3, _h4, _h5, _h6 = st.columns([2, 1.2, 1, 1, 1, 1])

with _h1:
    st.markdown(
        f"<div style='background:{_bg};border:1px solid {_bc}44;"
        f"border-top:3px solid {_bc};border-radius:16px;padding:20px 22px;'>"
        "<div style='font-size:10px;font-weight:700;letter-spacing:2px;"
        "text-transform:uppercase;color:#475569;margin-bottom:10px;'>"
        "Financial Health &amp; Risk Score</div>"
        "<div style='display:flex;align-items:center;gap:12px;'>"
        f"<div style='font-family:JetBrains Mono,monospace;font-size:54px;"
        f"font-weight:600;color:{_bc};line-height:1;'>{_sc}</div>"
        f"<div><div style='font-size:11px;color:#64748B;'>dari 100</div>"
        f"<div style='font-size:15px;font-weight:800;color:{_bc};margin-top:2px;'>{_em} {_bd}</div>"
        "</div></div>"
        f"<div style='background:#1E2433;border-radius:99px;height:6px;margin-top:12px;overflow:hidden;'>"
        f"<div style='width:{_sc}%;height:100%;background:{_bc};border-radius:99px;'></div></div>"
        "<div style='font-size:11px;color:#475569;margin-top:6px;'>"
        "Skor tinggi = risiko tinggi · Target: di bawah 30</div>"
        f"<div style='display:flex;gap:12px;margin-top:10px;padding-top:10px;"
        f"border-top:1px solid #1E2433;flex-wrap:wrap;'>"
        f"<span style='font-size:11px;color:#64748B;'>📊 Lifestyle: <b style='color:{_bc};font-family:JetBrains Mono,monospace;'>{_lp}%</b></span>"
        f"<span style='font-size:11px;color:#64748B;'>🏷️ Ratio: <b style='color:#10B981;font-family:JetBrains Mono,monospace;'>{risk_data.get('comp1',0)}</b> pts</span>"
        f"<span style='font-size:11px;color:#64748B;'>💰 Spend: <b style='color:#10B981;font-family:JetBrains Mono,monospace;'>{risk_data.get('comp2',0)}</b> pts</span>"
        "</div></div>",
        unsafe_allow_html=True,
    )

with _h2:
    st.markdown(
        "<div style='background:#1A1F2E;border:1px solid #252D3F;"
        "border-radius:16px;padding:20px;text-align:center;height:100%;'>"
        f"<div style='font-size:36px;margin-bottom:8px;'>{personality['emoji']}</div>"
        f"<div style='font-size:13px;font-weight:800;color:{personality['color']};margin-bottom:5px;'>"
        f"{personality['label']}</div>"
        f"<div style='font-size:11px;color:#64748B;line-height:1.5;'>{personality['desc']}</div>"
        "<div style='margin-top:10px;padding-top:8px;border-top:1px solid #252D3F;"
        "font-size:10px;color:#334155;text-transform:uppercase;letter-spacing:1.5px;font-weight:700;'>"
        "Spending Profile</div></div>",
        unsafe_allow_html=True,
    )

_kpis = [
    ("💵 Pemasukan",    _fmt(summary["total_in"]),  "Total masuk",       "#10B981","#10B981"),
    ("💸 Pengeluaran",  _fmt(summary["total_out"]), "Total keluar",      "#F59E0B","#F59E0B"),
    ("🏦 Saldo",        _fmt(summary["saldo"]),     "Surplus" if summary["saldo"]>=0 else "Defisit",
     _saldo_color, _saldo_color),
    ("🔥 Streak",       f"{streak}h",               "Hari hemat berturut","#34D399","#34D399"),
]
for _col, (_lb,_vl,_sb,_vc,_tc) in zip([_h3,_h4,_h5,_h6], _kpis):
    _col.markdown(
        f"<div style='background:#1A1F2E;border:1px solid #252D3F;"
        f"border-top:3px solid {_tc};border-radius:16px;padding:16px;'>"
        f"<div style='font-size:10px;font-weight:700;letter-spacing:1.5px;"
        f"text-transform:uppercase;color:#475569;margin-bottom:6px;'>{_lb}</div>"
        f"<div style='font-family:JetBrains Mono,monospace;font-size:22px;"
        f"font-weight:600;color:{_vc};line-height:1;'>{_vl}</div>"
        f"<div style='font-size:11px;color:#475569;margin-top:5px;'>{_sb}</div>"
        "</div>",
        unsafe_allow_html=True,
    )

st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)

# Smart Insights
if insights:
    with st.expander("💡 Smart Insights — klik untuk lihat analisis otomatis", expanded=False):
        _cm = {"warning":"#1C1A0D","danger":"#1C0D0D","success":"#0D1C13","info":"#0D131C"}
        _bm = {"warning":"#F59E0B","danger":"#EF4444","success":"#10B981","info":"#3B82F6"}
        for _i in insights:
            st.markdown(
                f"<div style='background:{_cm.get(_i['type'],'#1A1F2E')};"
                f"border-left:3px solid {_bm.get(_i['type'],'#252D3F')};"
                f"border-radius:8px;padding:10px 14px;margin-bottom:6px;"
                f"font-size:13px;color:#CBD5E1;line-height:1.6;'>"
                f"{_i['icon']} {_i['message']}</div>",
                unsafe_allow_html=True,
            )

# ══════════════════════════════════════════════════════════
#  TABS
# ══════════════════════════════════════════════════════════
tab1, tab2, tab3, tab4 = st.tabs([
    "📊  Dashboard",
    "💰  Catat Transaksi",
    "🎯  Kampanye & Gamifikasi",
    "📋  Laporan & Export",
])

with tab1:
    from components.charts import (
        render_donut_chart, render_forecast_chart,
        render_calendar_heatmap, render_monthly_bar,
    )
    c1, c2 = st.columns([1.3, 1], gap="medium")
    with c1:
        render_donut_chart(df_cashout_m)
        st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)
        render_monthly_bar(df_all)
    with c2:
        render_forecast_chart(forecast)
        st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)
        render_calendar_heatmap(daily_totals)

with tab2:
    from components.input_form import render_input_form
    from components.risk_matrix import render_risk_matrix
    c1, c2 = st.columns([1, 1.3], gap="medium")
    with c1:
        render_input_form()
    with c2:
        render_risk_matrix(ratio_data)

with tab3:
    from components.campaign_widget import render_campaign_widget
    from components.badges import render_badges_section, render_lifestyle_calculator
    c1, c2 = st.columns([1, 1], gap="medium")
    with c1:
        render_campaign_widget()
    with c2:
        render_badges_section(df_all, daily_totals)
        st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)
        render_lifestyle_calculator()

with tab4:
    from components.audit_table import render_audit_table
    render_audit_table(
        df=df_all,
        risk_data=risk_data,
        ratio_data=ratio_data,
        personality=personality,
        monthly_budget=summary["total_in"],   # gunakan pemasukan sebagai referensi
        show_all=False,
    )