# utils/export_pdf.py
from fpdf import FPDF
from datetime import datetime
import pandas as pd
from config.settings import APP_TITLE, UNIVERSITY_NAME, CAMPAIGN_TAG


def _safe(text: str) -> str:
    """Ganti karakter non-latin1 agar aman di fpdf2 Helvetica."""
    replacements = {
        "\u2014": "-", "\u2013": "-", "\u2018": "'", "\u2019": "'",
        "\u201C": '"', "\u201D": '"', "\u2026": "...", "\u00e2\u0080\x94": "-",
        "\u2022": "*", "\u00b7": "*",
    }
    for k, v in replacements.items():
        text = text.replace(k, v)
    # Strip semua karakter di luar latin-1
    return text.encode("latin-1", errors="replace").decode("latin-1")


def _fmt(n: int) -> str:
    return f"Rp {int(n):,}".replace(",", ".")


class AuditReportPDF(FPDF):
    def header(self):
        self.set_fill_color(5, 150, 105)   # Emerald
        self.rect(0, 0, 210, 20, "F")
        self.set_font("Helvetica", "B", 12)
        self.set_text_color(255, 255, 255)
        self.set_xy(10, 4)
        self.cell(130, 10, _safe(f"{CAMPAIGN_TAG} -- Audit Laporan Keuangan Mahasiswa"), ln=False)
        self.set_font("Helvetica", "", 8)
        self.set_xy(150, 7)
        self.cell(50, 6, _safe(UNIVERSITY_NAME), align="R")
        self.ln(20)

    def footer(self):
        self.set_y(-12)
        self.set_font("Helvetica", "I", 8)
        self.set_text_color(100, 116, 139)
        self.cell(0, 6, _safe(f"Halaman {self.page_no()} | Digenerate oleh {APP_TITLE} Dashboard"), align="C")


def generate_audit_pdf(df, risk_data, ratio_data, personality, monthly_budget) -> bytes:
    pdf = AuditReportPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()

    # ── Judul
    pdf.set_font("Helvetica", "B", 15)
    pdf.set_text_color(5, 150, 105)
    pdf.cell(0, 10, "LAPORAN AUDIT RISIKO INFLASI GAYA HIDUP", ln=True, align="C")
    pdf.set_font("Helvetica", "", 10)
    pdf.set_text_color(100, 116, 139)
    pdf.cell(0, 6, _safe(f"Digenerate: {datetime.now().strftime('%d %B %Y pukul %H:%M WIB')}"),
             ln=True, align="C")
    pdf.ln(4)

    # ── Risk Score Box
    score = risk_data["score"]
    band  = risk_data["band"]
    cmap  = {"Aman":(5,150,105),"Waspada":(217,119,6),"Bahaya":(220,38,38),"Kritis":(127,29,29)}
    r, g, b = cmap.get(band, (5, 150, 105))
    pdf.set_fill_color(r, g, b)
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("Helvetica", "B", 12)
    pdf.rect(10, pdf.get_y(), 190, 16, "F")
    pdf.set_xy(10, pdf.get_y() + 2)
    pdf.cell(95, 10, _safe(f"Risk Score: {score}/100  ({band})"), ln=False)
    pdf.cell(95, 10, _safe(f"Profil: {personality['label']}"), ln=True, align="R")
    pdf.ln(6)

    # ── Ringkasan
    pdf.set_font("Helvetica", "B", 11)
    pdf.set_text_color(5, 150, 105)
    pdf.cell(0, 8, "RINGKASAN KEUANGAN BULAN INI", ln=True)
    pdf.set_draw_color(5, 150, 105)
    pdf.line(10, pdf.get_y(), 200, pdf.get_y())
    pdf.ln(3)
    pdf.set_font("Helvetica", "", 10)
    pdf.set_text_color(30, 41, 59)

    rows = [
        ("Total Pengeluaran",           _fmt(ratio_data["total"])),
        ("Kebutuhan Pokok (Esensial)",  _fmt(ratio_data["esensial"])),
        ("Lifestyle (Non-Esensial)",    _fmt(ratio_data["lifestyle"])),
        ("Budget Bulanan",              _fmt(monthly_budget)),
        ("Lifestyle Ratio",             f"{ratio_data['lifestyle_pct']}%"),
        ("Status Risiko",               _safe(f"{band}")),
    ]
    for label, val in rows:
        pdf.set_fill_color(245, 247, 250)
        pdf.cell(100, 7, f"  {_safe(label)}", border=0, fill=True)
        pdf.cell(90,  7, _safe(val), border=0, fill=False, align="R", ln=True)
        pdf.ln(1)
    pdf.ln(4)

    # ── Warning
    if ratio_data["lifestyle_pct"] > 30:
        pdf.set_fill_color(254, 226, 226)
        pdf.set_text_color(185, 28, 28)
        pdf.set_font("Helvetica", "B", 10)
        y0 = pdf.get_y()
        pdf.rect(10, y0, 190, 14, "F")
        pdf.set_xy(10, y0 + 2)
        pdf.multi_cell(190, 5, _safe(
            f"PERINGATAN: Lifestyle ratio {ratio_data['lifestyle_pct']}% "
            "melebihi batas aman 30%. Uang saku rawan habis sebelum akhir bulan."
        ))
        pdf.ln(4)

    # ── Tabel transaksi
    if df.empty:
        pdf.set_font("Helvetica", "I", 10)
        pdf.set_text_color(100, 116, 139)
        pdf.cell(0, 8, "Belum ada transaksi yang dicatat.", ln=True)
    else:
        pdf.set_font("Helvetica", "B", 11)
        pdf.set_text_color(5, 150, 105)
        pdf.cell(0, 8, "DETAIL TRANSAKSI (50 TERAKHIR)", ln=True)
        pdf.set_draw_color(5, 150, 105)
        pdf.line(10, pdf.get_y(), 200, pdf.get_y())
        pdf.ln(3)

        pdf.set_fill_color(5, 150, 105)
        pdf.set_text_color(255, 255, 255)
        pdf.set_font("Helvetica", "B", 8)
        headers = ["Tanggal", "Tipe", "Kategori", "Jumlah (Rp)", "Catatan"]
        widths  = [25, 22, 68, 38, 37]
        for h, w in zip(headers, widths):
            pdf.cell(w, 7, h, border=0, fill=True)
        pdf.ln()

        pdf.set_font("Helvetica", "", 8)
        for i, (_, row) in enumerate(df.head(50).iterrows()):
            bg = (245, 247, 250) if i % 2 == 0 else (255, 255, 255)
            pdf.set_fill_color(*bg)
            pdf.set_text_color(30, 41, 59)
            tipe_s = "Lifestyle" if "Lifestyle" in str(row.get("tipe","")) else "Esensial"
            try:
                dt_str = pd.Timestamp(row["date"]).strftime("%d/%m/%Y")
            except Exception:
                dt_str = str(row["date"])[:10]
            vals = [
                dt_str,
                tipe_s,
                _safe(str(row.get("kategori",""))[:35]),
                _safe(f"{int(row.get('amount',0)):,}".replace(",",".")),
                _safe(str(row.get("notes",""))[:25]),
            ]
            for val, w in zip(vals, widths):
                pdf.cell(w, 6, val, border=0, fill=True)
            pdf.ln()

    # ── Rekomendasi
    pdf.add_page()
    pdf.set_font("Helvetica", "B", 11)
    pdf.set_text_color(5, 150, 105)
    pdf.cell(0, 8, "REKOMENDASI AKSI", ln=True)
    pdf.set_draw_color(5, 150, 105)
    pdf.line(10, pdf.get_y(), 200, pdf.get_y())
    pdf.ln(4)
    pdf.set_font("Helvetica", "", 10)
    pdf.set_text_color(30, 41, 59)
    recs = [
        "1. Batasi pengeluaran kopi/kafe maksimal 2x per minggu.",
        "2. Prioritaskan makan di Kantin Tiga Saudara atau Warteg Kharisma Bahari.",
        "3. Review langganan streaming -- batalkan yang tidak aktif digunakan.",
        "4. Ikuti challenge #FrugalCampus untuk membangun kebiasaan hemat.",
        "5. Catat setiap pengeluaran harian agar lifestyle ratio tetap di bawah 30%.",
        "6. Alokasikan minimal 10% uang saku untuk dana darurat.",
    ]
    for rec in recs:
        pdf.cell(0, 7, _safe(rec), ln=True)
        pdf.ln(1)

    return bytes(pdf.output())