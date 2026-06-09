# components/risk_matrix.py
import streamlit as st
import plotly.graph_objects as go
from config.settings import LIFESTYLE_WARNING_THRESHOLD

def _fmt(n): return f"Rp {int(n):,}".replace(",",".")

def _sec(t):
    st.markdown(
        f"<div style='font-size:11px;font-weight:700;letter-spacing:2px;"
        f"text-transform:uppercase;color:#10B981;padding-bottom:10px;"
        f"border-bottom:1px solid #1E2433;margin-bottom:16px;'>{t}</div>",
        unsafe_allow_html=True)

def render_risk_matrix(ratio_data: dict):
    _sec("🎯 Lifestyle Risk Matrix")
    pct_l  = ratio_data["lifestyle_pct"]
    pct_e  = ratio_data["esensial_pct"]
    status = ratio_data["status"]

    if pct_l > LIFESTYLE_WARNING_THRESHOLD:
        is_k  = status == "Kritis"
        brd   = "#7F1D1D" if is_k else "#DC2626"
        bg    = "#1C0A0A" if is_k else "#1C0D0D"
        icon  = "💀" if is_k else "🚨"
        title = "KRITIS: Inflasi Gaya Hidup Parah!" if is_k else "BAHAYA: Lifestyle Inflation Terdeteksi!"
        st.markdown(
            f"<div style='background:{bg};border:2px solid {brd};"
            f"border-left:5px solid {brd};border-radius:12px;"
            f"padding:14px 18px;margin-bottom:14px;'>"
            f"<div style='font-size:14px;font-weight:800;color:{brd};margin-bottom:5px;'>{icon} {title}</div>"
            f"<div style='font-size:13px;color:#FCA5A5;line-height:1.6;'>"
            f"Lifestyle spending kamu <b>{pct_l}%</b> dari total — melewati batas aman <b>30%</b>.<br>"
            f"<b>Uang saku rawan habis sebelum akhir bulan.</b></div></div>",
            unsafe_allow_html=True)

    fig = go.Figure()
    fig.add_trace(go.Bar(
        name="Kebutuhan Pokok", x=[pct_e], y=[""], orientation="h",
        marker_color="#059669", text=f"Esensial {pct_e}%",
        textposition="inside", insidetextanchor="middle",
        textfont=dict(color="white", size=12, family="Plus Jakarta Sans"),
    ))
    fig.add_trace(go.Bar(
        name="Lifestyle", x=[pct_l], y=[""], orientation="h",
        marker_color="#DC2626" if pct_l > 30 else "#F59E0B",
        text=f"Lifestyle {pct_l}%", textposition="inside",
        insidetextanchor="middle",
        textfont=dict(color="white", size=12, family="Plus Jakarta Sans"),
    ))
    fig.add_shape(type="line", x0=30, x1=30, y0=-0.45, y1=0.45,
                  line=dict(color="#EF4444", width=2, dash="dot"))
    fig.add_annotation(x=30, y=0.52, text="Batas 30%", showarrow=False,
                       font=dict(size=10, color="#EF4444", family="Plus Jakarta Sans"))
    fig.update_layout(
        barmode="stack", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        xaxis=dict(range=[0,100], showgrid=False, visible=False),
        yaxis=dict(showgrid=False, visible=False),
        showlegend=True,
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0,
                    font=dict(size=11, family="Plus Jakarta Sans", color="#94A3B8"),
                    bgcolor="rgba(0,0,0,0)"),
        height=110, margin=dict(l=0,r=0,t=28,b=0),
    )
    st.plotly_chart(fig, use_container_width=True)

    c1, c2, c3 = st.columns(3)
    cards = [
        ("Kebutuhan Pokok", _fmt(ratio_data["esensial"]), f"{pct_e}% dari total", "#10B981"),
        ("Lifestyle",       _fmt(ratio_data["lifestyle"]), f"{pct_l}% dari total",
         "#EF4444" if pct_l > 30 else "#F59E0B"),
        ("Total Pengeluaran", _fmt(ratio_data["total"]), "Bulan ini", "#64748B"),
    ]
    for col, (label, val, sub, clr) in zip([c1,c2,c3], cards):
        col.markdown(
            f"<div style='background:#1A1F2E;border:1px solid #252D3F;"
            f"border-top:3px solid {clr};border-radius:12px;padding:14px;'>"
            f"<div style='font-size:10px;font-weight:700;letter-spacing:1.5px;"
            f"text-transform:uppercase;color:#475569;margin-bottom:4px;'>{label}</div>"
            f"<div style='font-family:JetBrains Mono,monospace;font-size:17px;"
            f"font-weight:600;color:{clr};'>{val}</div>"
            f"<div style='font-size:11px;color:#475569;margin-top:2px;'>{sub}</div>"
            "</div>",
            unsafe_allow_html=True)

    st.markdown(
        "<div style='display:flex;gap:16px;margin-top:10px;padding:10px 14px;"
        "background:#1A1F2E;border-radius:10px;border:1px solid #252D3F;flex-wrap:wrap;'>"
        "<span style='font-size:12px;color:#64748B;'>"
        "<span style='display:inline-block;width:8px;height:8px;border-radius:50%;"
        "background:#10B981;margin-right:6px;vertical-align:middle;'></span><b>Aman</b>: ≤ 30%</span>"
        "<span style='font-size:12px;color:#64748B;'>"
        "<span style='display:inline-block;width:8px;height:8px;border-radius:50%;"
        "background:#EF4444;margin-right:6px;vertical-align:middle;'></span><b>Bahaya</b>: 31–50%</span>"
        "<span style='font-size:12px;color:#64748B;'>"
        "<span style='display:inline-block;width:8px;height:8px;border-radius:50%;"
        "background:#7F1D1D;margin-right:6px;vertical-align:middle;'></span><b>Kritis</b>: &gt; 50%</span>"
        "</div>",
        unsafe_allow_html=True)