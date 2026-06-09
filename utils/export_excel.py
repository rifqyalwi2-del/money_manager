# utils/export_excel.py
# Export transaksi ke Excel .xlsx dengan formatting profesional
# 3 sheet: Transaksi, Ringkasan Bulanan, Dashboard

import io
from datetime import datetime
import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import (
    Font, PatternFill, Alignment, Border, Side, GradientFill
)
from openpyxl.utils import get_column_letter
from openpyxl.chart import BarChart, Reference, PieChart
from openpyxl.chart.series import DataPoint


# ── Warna palette (dark emerald theme)
C_HEADER_BG   = "064E3B"   # emerald gelap
C_HEADER_FG   = "FFFFFF"
C_ESENSIAL_BG = "D1FAE5"   # emerald muda
C_ESENSIAL_FG = "065F46"
C_LIFESTYLE_BG= "FEF3C7"   # amber muda
C_LIFESTYLE_FG= "92400E"
C_ALT_ROW     = "F0FDF4"   # sangat muda
C_WHITE       = "FFFFFF"
C_TITLE_BG    = "059669"   # emerald
C_DANGER_BG   = "FEE2E2"
C_DANGER_FG   = "991B1B"
C_SUMMARY_HDR = "1F2937"   # charcoal
C_ACCENT      = "10B981"

FONT_NAME = "Arial"

def _border(style="thin"):
    s = Side(style=style, color="E5E7EB")
    return Border(left=s, right=s, top=s, bottom=s)

def _fill(hex_color):
    return PatternFill("solid", fgColor=hex_color)

def _font(bold=False, color="000000", size=10, italic=False):
    return Font(name=FONT_NAME, bold=bold, color=color, size=size, italic=italic)

def _align(h="left", v="center", wrap=False):
    return Alignment(horizontal=h, vertical=v, wrap_text=wrap)


def generate_excel(df: pd.DataFrame, ratio_data: dict, risk_data: dict) -> bytes:
    wb = Workbook()

    # ── Sheet 1: Transaksi
    _sheet_transaksi(wb, df)

    # ── Sheet 2: Ringkasan Bulanan
    _sheet_ringkasan(wb, df)

    # ── Sheet 3: Dashboard
    _sheet_dashboard(wb, df, ratio_data, risk_data)

    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()


def _sheet_transaksi(wb: Workbook, df: pd.DataFrame):
    ws = wb.active
    ws.title = "📋 Transaksi"
    ws.sheet_view.showGridLines = False

    # ── Title row
    ws.merge_cells("A1:K1")
    t = ws["A1"]
    t.value = "🔍 UPebalInflasi — Detail Transaksi"
    t.font  = _font(bold=True, color=C_HEADER_FG, size=13)
    t.fill  = _fill(C_HEADER_BG)
    t.alignment = _align("center")
    ws.row_dimensions[1].height = 28

    # ── Sub title
    ws.merge_cells("A2:K2")
    s = ws["A2"]
    s.value = f"Digenerate: {datetime.now().strftime('%d %B %Y, %H:%M WIB')}  |  Total: {len(df)} transaksi"
    s.font  = _font(italic=True, color="6B7280", size=9)
    s.fill  = _fill("F9FAFB")
    s.alignment = _align("center")
    ws.row_dimensions[2].height = 18

    # ── Column headers
    headers = [
        ("No",          5),
        ("Tanggal",     13),
        ("Tipe",        14),
        ("Kategori",    38),
        ("Jumlah (Rp)", 16),
        ("Catatan",     28),
        ("Lifestyle?",  11),
        ("Hari",        10),
        ("Minggu ke-",  11),
        ("Bulan",        8),
        ("Tahun",        8),
    ]
    for col_idx, (name, width) in enumerate(headers, 1):
        cell = ws.cell(row=3, column=col_idx, value=name)
        cell.font      = _font(bold=True, color=C_HEADER_FG, size=10)
        cell.fill      = _fill(C_SUMMARY_HDR)
        cell.alignment = _align("center")
        cell.border    = _border()
        ws.column_dimensions[get_column_letter(col_idx)].width = width
    ws.row_dimensions[3].height = 22

    # ── Data rows
    if df.empty:
        ws.merge_cells("A4:K4")
        e = ws["A4"]
        e.value = "Belum ada data transaksi."
        e.font  = _font(italic=True, color="9CA3AF")
        e.alignment = _align("center")
        return

    df2 = df.copy()
    df2["date"] = pd.to_datetime(df2["date"], errors="coerce")
    df2 = df2.dropna(subset=["date"]).sort_values("date", ascending=False).reset_index(drop=True)

    DAY_ID = ["Senin","Selasa","Rabu","Kamis","Jumat","Sabtu","Minggu"]

    for i, (_, row) in enumerate(df2.iterrows()):
        r        = i + 4
        is_life  = "Lifestyle" in str(row.get("tipe", ""))
        bg       = C_LIFESTYLE_BG if is_life else (C_ALT_ROW if i % 2 == 0 else C_WHITE)
        fg_tipe  = C_LIFESTYLE_FG if is_life else C_ESENSIAL_FG
        bg_tipe  = C_LIFESTYLE_BG if is_life else C_ESENSIAL_BG
        dt       = row["date"]
        wom      = (dt.day - 1) // 7 + 1

        vals = [
            i + 1,
            dt.strftime("%d %b %Y"),
            "Lifestyle" if is_life else "Esensial",
            str(row.get("kategori", "")),
            int(row.get("amount", 0)),
            str(row.get("notes", "")),
            "Ya" if is_life else "Tidak",
            DAY_ID[dt.dayofweek],
            wom,
            dt.month,
            dt.year,
        ]
        aligns = ["center","center","center","left","right","left","center","center","center","center","center"]

        for col_idx, (val, aln) in enumerate(zip(vals, aligns), 1):
            cell = ws.cell(row=r, column=col_idx, value=val)
            cell.font      = _font(color="374151", size=9)
            cell.alignment = _align(aln)
            cell.border    = _border()

            # Baris background
            if col_idx == 3:
                cell.fill = _fill(bg_tipe)
                cell.font = _font(bold=True, color=fg_tipe, size=9)
            elif col_idx == 5:
                cell.fill = _fill(bg)
                cell.font = _font(bold=True, color=fg_tipe if is_life else "065F46", size=9)
            else:
                cell.fill = _fill(bg)

        ws.row_dimensions[r].height = 17

    # ── Freeze panes
    ws.freeze_panes = "A4"

    # ── Totals row
    last_row = len(df2) + 4
    ws.merge_cells(f"A{last_row}:D{last_row}")
    t = ws.cell(row=last_row, column=1, value="TOTAL")
    t.font      = _font(bold=True, color=C_HEADER_FG, size=10)
    t.fill      = _fill(C_HEADER_BG)
    t.alignment = _align("center")

    total_cell = ws.cell(row=last_row, column=5,
                          value=f"=SUM(E4:E{last_row-1})")
    total_cell.font      = _font(bold=True, color=C_HEADER_FG, size=10)
    total_cell.fill      = _fill(C_HEADER_BG)
    total_cell.alignment = _align("right")
    total_cell.number_format = "#,##0"
    total_cell.border    = _border()
    ws.row_dimensions[last_row].height = 20


def _sheet_ringkasan(wb: Workbook, df: pd.DataFrame):
    ws = wb.create_sheet("📊 Ringkasan Bulanan")
    ws.sheet_view.showGridLines = False

    # Title
    ws.merge_cells("A1:G1")
    t = ws["A1"]
    t.value = "📊 Ringkasan Bulanan per Kategori"
    t.font  = _font(bold=True, color=C_HEADER_FG, size=13)
    t.fill  = _fill(C_HEADER_BG)
    t.alignment = _align("center")
    ws.row_dimensions[1].height = 28

    if df.empty:
        ws.merge_cells("A2:G2")
        e = ws["A2"]
        e.value = "Belum ada data."
        e.font  = _font(italic=True, color="9CA3AF")
        e.alignment = _align("center")
        return

    df2 = df.copy()
    df2["date"]  = pd.to_datetime(df2["date"], errors="coerce")
    df2 = df2.dropna(subset=["date"])
    df2["month_label"] = df2["date"].dt.strftime("%B %Y")
    df2["month_sort"]  = df2["date"].dt.to_period("M").astype(str)

    # Headers
    hdrs = ["Bulan","Tipe","Kategori","Total (Rp)","Jml Transaksi","Rata-rata (Rp)","% dari Bulan"]
    widths = [16, 14, 38, 16, 14, 16, 14]
    for col_idx, (h, w) in enumerate(zip(hdrs, widths), 1):
        cell = ws.cell(row=2, column=col_idx, value=h)
        cell.font      = _font(bold=True, color=C_HEADER_FG, size=10)
        cell.fill      = _fill(C_SUMMARY_HDR)
        cell.alignment = _align("center")
        cell.border    = _border()
        ws.column_dimensions[get_column_letter(col_idx)].width = w
    ws.row_dimensions[2].height = 22

    summary = (
        df2.groupby(["month_sort","month_label","tipe","kategori"])["amount"]
        .agg(total="sum", count="count", avg="mean")
        .reset_index()
        .sort_values(["month_sort","tipe","total"], ascending=[False,True,False])
    )

    # Monthly totals for % calc
    month_totals = df2.groupby("month_sort")["amount"].sum().to_dict()

    row_i = 3
    prev_month = None
    for _, r in summary.iterrows():
        is_life  = "Lifestyle" in str(r["tipe"])
        bg       = C_LIFESTYLE_BG if is_life else C_ESENSIAL_BG
        fg       = C_LIFESTYLE_FG if is_life else C_ESENSIAL_FG
        month_t  = month_totals.get(r["month_sort"], 1)
        pct      = r["total"] / month_t * 100 if month_t else 0

        # Separator baris bulan baru
        if r["month_sort"] != prev_month and prev_month is not None:
            for c in range(1, 8):
                ws.cell(row=row_i, column=c).fill = _fill("E5E7EB")
                ws.row_dimensions[row_i].height = 4
            row_i += 1
        prev_month = r["month_sort"]

        vals   = [r["month_label"], "Lifestyle" if is_life else "Esensial",
                  r["kategori"], int(r["total"]), int(r["count"]), int(r["avg"]), f"{pct:.1f}%"]
        aligns = ["center","center","left","right","center","right","center"]

        for col_idx, (val, aln) in enumerate(zip(vals, aligns), 1):
            cell = ws.cell(row=row_i, column=col_idx, value=val)
            cell.fill      = _fill(bg)
            cell.font      = _font(color=fg, size=9, bold=(col_idx in [4]))
            cell.alignment = _align(aln)
            cell.border    = _border()
            if col_idx in [4, 6]:
                cell.number_format = "#,##0"

        ws.row_dimensions[row_i].height = 17
        row_i += 1

    ws.freeze_panes = "A3"


def _sheet_dashboard(wb: Workbook, df: pd.DataFrame, ratio_data: dict, risk_data: dict):
    ws = wb.create_sheet("🎯 Dashboard")
    ws.sheet_view.showGridLines = False

    # ── Title
    ws.merge_cells("A1:F1")
    t = ws["A1"]
    t.value = "🎯 UPebalInflasi — Dashboard Ringkasan"
    t.font  = _font(bold=True, color=C_HEADER_FG, size=14)
    t.fill  = _fill(C_HEADER_BG)
    t.alignment = _align("center")
    ws.row_dimensions[1].height = 32

    ws.merge_cells("A2:F2")
    s = ws["A2"]
    s.value = f"Digenerate: {datetime.now().strftime('%d %B %Y %H:%M WIB')}"
    s.font  = _font(italic=True, color="6B7280", size=9)
    s.fill  = _fill("F9FAFB")
    s.alignment = _align("center")

    # ── KPI Section
    def _kpi_card(row, col, label, value, bg, fg):
        ws.merge_cells(start_row=row, start_column=col, end_row=row, end_column=col+1)
        lbl = ws.cell(row=row, column=col, value=label)
        lbl.font      = _font(bold=True, color=C_HEADER_FG, size=9)
        lbl.fill      = _fill(C_SUMMARY_HDR)
        lbl.alignment = _align("center")
        lbl.border    = _border()
        ws.row_dimensions[row].height = 18

        ws.merge_cells(start_row=row+1, start_column=col, end_row=row+1, end_column=col+1)
        val = ws.cell(row=row+1, column=col, value=value)
        val.font      = _font(bold=True, color=fg, size=14)
        val.fill      = _fill(bg)
        val.alignment = _align("center")
        val.border    = _border()
        ws.row_dimensions[row+1].height = 26

    score = risk_data.get("score", 0)
    band  = risk_data.get("band", "Aman")
    lp    = ratio_data.get("lifestyle_pct", 0)
    total = ratio_data.get("total", 0)

    score_bg = {"Aman":"D1FAE5","Waspada":"FEF3C7","Bahaya":"FEE2E2","Kritis":"FCE7F3"}.get(band,"D1FAE5")
    score_fg = {"Aman":"065F46","Waspada":"92400E","Bahaya":"991B1B","Kritis":"9D174D"}.get(band,"065F46")

    _kpi_card(4, 1, "Risk Score", f"{score}/100 ({band})", score_bg, score_fg)
    _kpi_card(4, 3, "Lifestyle Ratio", f"{lp}%", C_LIFESTYLE_BG if lp>30 else C_ESENSIAL_BG,
              C_LIFESTYLE_FG if lp>30 else C_ESENSIAL_FG)
    _kpi_card(4, 5, "Total Pengeluaran", f"Rp {int(total):,}".replace(",","."), "EFF6FF", "1E40AF")

    # Warning box
    if lp > 30:
        ws.merge_cells("A7:F7")
        w = ws["A7"]
        w.value = f"⚠ BAHAYA: Lifestyle ratio {lp}% melebihi batas aman 30%. Uang saku rawan habis sebelum akhir bulan!"
        w.font  = _font(bold=True, color=C_DANGER_FG, size=10)
        w.fill  = _fill(C_DANGER_BG)
        w.alignment = _align("center", wrap=True)
        ws.row_dimensions[7].height = 24

    # ── Breakdown table
    start_r = 9
    ws.merge_cells(f"A{start_r}:F{start_r}")
    th = ws[f"A{start_r}"]
    th.value = "Breakdown Pengeluaran per Kategori (Bulan Ini)"
    th.font  = _font(bold=True, color=C_HEADER_FG, size=11)
    th.fill  = _fill(C_TITLE_BG)
    th.alignment = _align("center")
    ws.row_dimensions[start_r].height = 22

    if not df.empty:
        df2 = df.copy()
        df2["date"] = pd.to_datetime(df2["date"], errors="coerce")
        df2 = df2.dropna(subset=["date"])
        from datetime import date
        today = pd.Timestamp(date.today())
        df_m  = df2[(df2["date"].dt.year == today.year) & (df2["date"].dt.month == today.month)]

        hdr_r = start_r + 1
        for ci, h in enumerate(["Kategori","Tipe","Total (Rp)","% Total","Transaksi"], 1):
            cell = ws.cell(row=hdr_r, column=ci, value=h)
            cell.font      = _font(bold=True, color=C_HEADER_FG, size=9)
            cell.fill      = _fill(C_SUMMARY_HDR)
            cell.alignment = _align("center")
            cell.border    = _border()
        ws.row_dimensions[hdr_r].height = 18

        if not df_m.empty:
            by_cat = (df_m.groupby(["kategori","tipe"])["amount"]
                      .agg(total="sum", cnt="count").reset_index()
                      .sort_values("total", ascending=False))
            grand  = by_cat["total"].sum()

            for ri, (_, r) in enumerate(by_cat.iterrows()):
                rr    = hdr_r + 1 + ri
                is_l  = "Lifestyle" in str(r["tipe"])
                bg    = C_LIFESTYLE_BG if is_l else (C_ALT_ROW if ri % 2 == 0 else C_WHITE)
                fg    = C_LIFESTYLE_FG if is_l else C_ESENSIAL_FG
                pct   = r["total"] / grand * 100 if grand else 0

                for ci, (val, aln) in enumerate(zip(
                    [r["kategori"], "Lifestyle" if is_l else "Esensial",
                     int(r["total"]), f"{pct:.1f}%", int(r["cnt"])],
                    ["left","center","right","center","center"]
                ), 1):
                    cell = ws.cell(row=rr, column=ci, value=val)
                    cell.fill      = _fill(bg)
                    cell.font      = _font(color=fg, size=9, bold=(ci==3))
                    cell.alignment = _align(aln)
                    cell.border    = _border()
                    if ci == 3:
                        cell.number_format = "#,##0"
                ws.row_dimensions[rr].height = 17

    # Column widths dashboard
    for ci, w in enumerate([38,14,16,12,12,12], 1):
        ws.column_dimensions[get_column_letter(ci)].width = w