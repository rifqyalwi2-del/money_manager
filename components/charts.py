# components/charts.py
import streamlit as st
import plotly.graph_objects as go
import pandas as pd
from datetime import date, timedelta

DARK_BG    = "rgba(0,0,0,0)"
GRID_COLOR = "#1E2433"
TICK_COLOR = "#475569"
FONT_FAM   = "Plus Jakarta Sans"

def _sec(t):
    st.markdown(
        f"<div style='font-size:11px;font-weight:700;letter-spacing:2px;"
        f"text-transform:uppercase;color:#10B981;padding-bottom:10px;"
        f"border-bottom:1px solid #1E2433;margin-bottom:14px;'>{t}</div>",
        unsafe_allow_html=True)

def _base(h=260):
    return dict(
        paper_bgcolor=DARK_BG, plot_bgcolor=DARK_BG,
        font=dict(family=FONT_FAM, color=TICK_COLOR),
        height=h, margin=dict(l=8,r=8,t=10,b=8),
    )

def render_donut_chart(df):
    _sec("📊 Breakdown Pengeluaran per Kategori")
    if df is None or (hasattr(df, "empty") and df.empty):
        st.info("Belum ada data pengeluaran. Tambahkan di tab Catat Transaksi.")
        return

    # Filter Cash Out saja jika kolom flow ada
    df2 = df.copy()
    if "flow" in df2.columns:
        df2 = df2[df2["flow"] == "Cash Out"]
    if df2.empty:
        st.info("Belum ada data pengeluaran.")
        return

    by_cat = df2.groupby("kategori")["amount"].sum().reset_index().sort_values("amount", ascending=False)

    # Palette 15 warna yang kontras dan variatif (dark theme)
    PALETTE = [
        "#10B981",  # emerald
        "#F59E0B",  # amber
        "#3B82F6",  # blue
        "#EF4444",  # red
        "#A78BFA",  # purple
        "#F97316",  # orange
        "#06B6D4",  # cyan
        "#EC4899",  # pink
        "#84CC16",  # lime
        "#F43F5E",  # rose
        "#8B5CF6",  # violet
        "#14B8A6",  # teal
        "#FBBF24",  # yellow
        "#6366F1",  # indigo
        "#34D399",  # light emerald
    ]

    colors = PALETTE[:len(by_cat)]
    total  = by_cat["amount"].sum()

    fig = go.Figure(go.Pie(
        labels=by_cat["kategori"],
        values=by_cat["amount"],
        hole=0.58,
        textinfo="percent",
        textposition="inside",
        textfont=dict(size=11, family=FONT_FAM, color="white"),
        marker=dict(
            colors=colors,
            line=dict(color="#0F1117", width=3),
        ),
        hovertemplate=(
            "<b>%{label}</b><br>"
            "Rp %{value:,.0f}<br>"
            "%{percent}<extra></extra>"
        ),
        pull=[0.04 if i == 0 else 0 for i in range(len(by_cat))],
    ))
    fig.update_layout(
        **_base(300),
        showlegend=True,
        legend=dict(
            font=dict(size=10, color="#94A3B8"),
            bgcolor="rgba(26,31,46,0.8)",
            bordercolor="#252D3F",
            borderwidth=1,
            orientation="v",
            x=1.02,
            y=0.5,
            yanchor="middle",
        ),
        annotations=[dict(
            text=f"<b>Total</b><br>Rp {int(total):,}".replace(",","."),
            x=0.5, y=0.5,
            font=dict(size=12, color="#E2E8F0", family="JetBrains Mono"),
            showarrow=False,
        )],
    )
    st.plotly_chart(fig, use_container_width=True)

    # Bar breakdown di bawah donut — lebih informatif
    top5 = by_cat.head(5)
    bar_colors = PALETTE[:len(top5)]
    fig2 = go.Figure(go.Bar(
        x=top5["amount"],
        y=top5["kategori"],
        orientation="h",
        marker=dict(color=bar_colors, line=dict(color="#0F1117", width=1)),
        text=[f"Rp {int(v):,}".replace(",",".") for v in top5["amount"]],
        textposition="outside",
        textfont=dict(size=10, color="#94A3B8"),
        hovertemplate="<b>%{y}</b><br>Rp %{x:,.0f}<extra></extra>",
    ))
    layout2 = _base(180)
    layout2.update(dict(
        xaxis=dict(showgrid=False, visible=False),
        yaxis=dict(tickfont=dict(size=10, color="#94A3B8"), autorange="reversed"),
        margin=dict(l=8,r=80,t=4,b=8),
        title=dict(text="Top 5 Kategori", font=dict(size=11, color="#475569"), x=0),
    ))
    fig2.update_layout(**layout2)
    st.plotly_chart(fig2, use_container_width=True)

def render_forecast_chart(forecast_data):
    _sec("📈 Prediksi Ketahanan Dana (Forecasting)")
    if not forecast_data.get("dates"): st.info("Data belum cukup."); return
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=forecast_data["dates"], y=forecast_data["actuals"],
        mode="lines+markers", name="Saldo Aktual",
        line=dict(color="#10B981", width=2.5), marker=dict(size=4, color="#10B981"),
    ))
    if forecast_data.get("forecast_dates"):
        cx = [forecast_data["dates"][-1]] + forecast_data["forecast_dates"]
        cy = [forecast_data["actuals"][-1]] + forecast_data["forecast_vals"]
        fig.add_trace(go.Scatter(
            x=cx, y=cy, mode="lines+markers", name="Proyeksi AI",
            line=dict(color="#A78BFA", width=2, dash="dot"),
            marker=dict(size=5, color="#A78BFA", symbol="diamond"),
        ))
    fig.add_hline(y=0, line_color="#EF4444", line_dash="dash", line_width=1,
                  annotation_text="Dana Habis", annotation_font_color="#EF4444",
                  annotation_font_size=10)
    if forecast_data.get("depletion_date"):
        fig.add_vline(x=forecast_data["depletion_date"], line_color="#EF4444",
                      line_dash="dot", line_width=1)
    layout = _base(250)
    layout.update(dict(
        xaxis=dict(gridcolor=GRID_COLOR, tickfont=dict(size=10, color=TICK_COLOR), tickformat="%d %b"),
        yaxis=dict(gridcolor=GRID_COLOR, tickfont=dict(size=10, color=TICK_COLOR),
                   tickprefix="Rp ", tickformat=",.0f"),
        legend=dict(bgcolor="#1A1F2E", bordercolor="#252D3F", borderwidth=1,
                    font=dict(size=11, color="#94A3B8"), orientation="h", yanchor="bottom", y=1.02),
    ))
    fig.update_layout(**layout)
    st.plotly_chart(fig, use_container_width=True)
    avg = forecast_data.get("avg_daily_out", 0)
    dl  = forecast_data.get("days_left")
    if dl:
        st.markdown(
            f"<div style='background:#1C0D0D;border:1px solid #7F1D1D;border-radius:10px;"
            f"padding:9px 14px;font-size:12px;color:#FCA5A5;margin-top:-4px;'>"
            f"⏳ Rata-rata harian <b>Rp {avg:,}</b> · Dana habis dalam <b>{dl} hari</b>.</div>".replace(",","."),
            unsafe_allow_html=True)
    else:
        st.markdown(
            f"<div style='background:#0D1C13;border:1px solid #064E3B;border-radius:10px;"
            f"padding:9px 14px;font-size:12px;color:#6EE7B7;margin-top:-4px;'>"
            f"✅ Rata-rata harian <b>Rp {avg:,}</b> · Dana aman hingga akhir periode.</div>".replace(",","."),
            unsafe_allow_html=True)

def render_calendar_heatmap(daily_totals):
    _sec("🗓️ Heatmap Pengeluaran")
    if daily_totals.empty: st.info("Belum ada data harian."); return
    dt = daily_totals.copy()
    dt["date"]    = pd.to_datetime(dt["date"])
    dt["week"]    = dt["date"].dt.isocalendar().week.astype(int)
    dt["weekday"] = dt["date"].dt.weekday
    labels = ["Sen","Sel","Rab","Kam","Jum","Sab","Min"]
    weeks  = sorted(dt["week"].unique())
    pivot  = dt.pivot_table(index="weekday", columns="week", values="total", aggfunc="sum")
    pivot  = pivot.reindex(index=range(7), columns=weeks, fill_value=None)
    fig = go.Figure(go.Heatmap(
        z=pivot.values, x=[f"W{w}" for w in weeks], y=labels,
        colorscale=[[0,"#0D1C13"],[0.33,"#065F46"],[0.66,"#059669"],[1,"#34D399"]],
        hovertemplate="<b>%{y}</b><br>Total: Rp %{z:,.0f}<extra></extra>",
        showscale=True,
        colorbar=dict(tickfont=dict(size=9, family="JetBrains Mono", color=TICK_COLOR), thickness=10, len=0.8),
    ))
    layout = _base(195)
    layout.update(dict(
        xaxis=dict(tickfont=dict(size=9, color=TICK_COLOR), side="top"),
        yaxis=dict(tickfont=dict(size=10, color=TICK_COLOR), autorange="reversed"),
        margin=dict(l=0,r=40,t=30,b=0),
    ))
    fig.update_layout(**layout)
    st.plotly_chart(fig, use_container_width=True)

def render_monthly_bar(df):
    _sec("📅 Tren Bulanan: Pemasukan vs Pengeluaran")
    if df.empty: return
    df2 = df.copy()
    df2["date"]  = pd.to_datetime(df2["date"], errors="coerce")
    df2 = df2.dropna(subset=["date"])
    df2["month"] = df2["date"].dt.to_period("M").astype(str)
    monthly = df2.groupby(["month","flow"])["amount"].sum().unstack(fill_value=0).reset_index()
    monthly.columns.name = None
    if "Cash In"  not in monthly.columns: monthly["Cash In"]  = 0
    if "Cash Out" not in monthly.columns: monthly["Cash Out"] = 0
    fig = go.Figure()
    fig.add_trace(go.Bar(name="Cash In (Pemasukan)", x=monthly["month"], y=monthly["Cash In"],
                          marker_color="#10B981", opacity=0.9))
    fig.add_trace(go.Bar(name="Cash Out (Pengeluaran)", x=monthly["month"], y=monthly["Cash Out"],
                          marker_color="#F59E0B", opacity=0.9))
    layout = _base(230)
    layout.update(dict(
        barmode="stack",
        xaxis=dict(gridcolor=GRID_COLOR, tickfont=dict(size=10, color=TICK_COLOR)),
        yaxis=dict(gridcolor=GRID_COLOR, tickfont=dict(size=10, color=TICK_COLOR),
                   tickprefix="Rp ", tickformat=",.0f"),
        legend=dict(bgcolor=DARK_BG, font=dict(size=11, color="#94A3B8"),
                    orientation="h", yanchor="bottom", y=1.02),
        margin=dict(l=8,r=8,t=30,b=8),
    ))
    fig.update_layout(**layout)
    st.plotly_chart(fig, use_container_width=True)