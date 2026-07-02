"""
generate_report.py
------------------
Generates a structured PDF competitor analysis report with proper Arabic support.
Reads: .tmp/company_profile.json + .tmp/final_analysis.json
Output: competitor_report_{date}.pdf

Usage:
  python tools/generate_report.py
  python tools/generate_report.py --output my_report.pdf
"""

import os
import json
import argparse
from datetime import datetime

import arabic_reshaper
from bidi.algorithm import get_display

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm
from reportlab.lib.colors import HexColor, white, black
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    HRFlowable, PageBreak
)
from reportlab.lib.enums import TA_RIGHT, TA_CENTER, TA_LEFT
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

# --- Font Registration ---
FONTS_DIR = "C:/Windows/Fonts/"
pdfmetrics.registerFont(TTFont("Ar", FONTS_DIR + "arial.ttf"))
pdfmetrics.registerFont(TTFont("ArB", FONTS_DIR + "arialbd.ttf"))
pdfmetrics.registerFont(TTFont("ArI", FONTS_DIR + "ariali.ttf"))

# --- Colors ---
PRIMARY   = HexColor("#6B2FD9")
SECONDARY = HexColor("#FF6B35")
LIGHT_PU  = HexColor("#F0EAFA")
LIGHT_GR  = HexColor("#F5F5F5")
DARK_GR   = HexColor("#222222")
MID_GR    = HexColor("#555555")
GREEN_BG  = HexColor("#E8F5E9")
RED_BG    = HexColor("#FFEBEE")

TMP_DIR            = ".tmp"
COMPANY_PROFILE_PATH = os.path.join(TMP_DIR, "company_profile.json")
ANALYSIS_PATH      = os.path.join(TMP_DIR, "final_analysis.json")


def ar(text):
    """Reshape Arabic text and apply BiDi for correct display in reportlab."""
    if not text:
        return u""
    text = unicode(text) if hasattr(__builtins__, 'unicode') else str(text)
    reshaped = arabic_reshaper.reshape(text)
    return get_display(reshaped)


def S(text):
    """Safe string — pass through English, reshape Arabic."""
    if not text:
        return u""
    s = str(text)
    # If contains Arabic characters, reshape
    for ch in s:
        if u'؀' <= ch <= u'ۿ':
            return ar(s)
    return s


def styles():
    return {
        "cover_title": ParagraphStyle(
            "CoverTitle",
            fontName="ArB", fontSize=22, textColor=white,
            alignment=TA_CENTER, spaceAfter=6, leading=28,
        ),
        "cover_sub": ParagraphStyle(
            "CoverSub",
            fontName="Ar", fontSize=11, textColor=white,
            alignment=TA_CENTER, spaceAfter=4, leading=16,
        ),
        "sec_hdr": ParagraphStyle(
            "SecHdr",
            fontName="ArB", fontSize=13, textColor=white,
            alignment=TA_RIGHT, spaceAfter=6, spaceBefore=10, leading=18,
        ),
        "comp_name": ParagraphStyle(
            "CompName",
            fontName="ArB", fontSize=12, textColor=PRIMARY,
            spaceAfter=3, leading=16,
        ),
        "body": ParagraphStyle(
            "Body",
            fontName="Ar", fontSize=9, textColor=DARK_GR,
            spaceAfter=4, leading=15, alignment=TA_RIGHT,
        ),
        "body_bold": ParagraphStyle(
            "BodyBold",
            fontName="ArB", fontSize=9, textColor=DARK_GR,
            spaceAfter=2, leading=14, alignment=TA_RIGHT,
        ),
        "label": ParagraphStyle(
            "Label",
            fontName="Ar", fontSize=8, textColor=MID_GR,
            spaceAfter=2, alignment=TA_RIGHT,
        ),
        "cell": ParagraphStyle(
            "Cell",
            fontName="Ar", fontSize=8, textColor=DARK_GR,
            leading=12, alignment=TA_RIGHT,
        ),
        "cell_hdr": ParagraphStyle(
            "CellHdr",
            fontName="ArB", fontSize=8, textColor=white,
            leading=12, alignment=TA_CENTER,
        ),
        "opp_body": ParagraphStyle(
            "OppBody",
            fontName="Ar", fontSize=9, textColor=DARK_GR,
            spaceAfter=5, leading=15, alignment=TA_RIGHT, leftIndent=8,
        ),
        "footer": ParagraphStyle(
            "Footer",
            fontName="Ar", fontSize=8, textColor=MID_GR,
            alignment=TA_CENTER,
        ),
    }


def colored_block(text, st, color=None):
    """A full-width colored header bar."""
    if color is None:
        color = PRIMARY
    tbl = Table(
        [[Paragraph(ar(text), st["sec_hdr"])]],
        colWidths=[17 * cm],
    )
    tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), color),
        ("TOPPADDING",    (0, 0), (-1, -1), 8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
        ("RIGHTPADDING",  (0, 0), (-1, -1), 12),
        ("LEFTPADDING",   (0, 0), (-1, -1), 12),
    ]))
    return [tbl, Spacer(1, 0.3 * cm)]


def build_cover(profile, analysis, st):
    elems = []

    # Cover band
    cover = Table([
        [Paragraph("Competitor Analysis Report", st["cover_title"])],
        [Paragraph(ar(u"تقني واعي | تقرير تحليل المنافسين"), st["cover_sub"])],
        [Paragraph(datetime.now().strftime("%B %Y"), st["cover_sub"])],
    ], colWidths=[17 * cm])
    cover.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), PRIMARY),
        ("TOPPADDING",    (0, 0), (-1, -1), 18),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 18),
        ("LEFTPADDING",   (0, 0), (-1, -1), 16),
        ("RIGHTPADDING",  (0, 0), (-1, -1), 16),
    ]))
    elems.append(cover)
    elems.append(Spacer(1, 0.8 * cm))

    # Stats row
    comps = analysis.get("competitors", [])
    stats = Table([
        [ar(u"عدد المنافسين"),
         ar(u"السوق المستهدف"),
         ar(u"تاريخ التقرير")],
        [str(len(comps)),
         S(profile.get("market", "MENA")),
         datetime.now().strftime("%d/%m/%Y")],
    ], colWidths=[5.6 * cm, 5.7 * cm, 5.7 * cm])
    stats.setStyle(TableStyle([
        ("FONTNAME",      (0, 0), (-1, 0),  "ArB"),
        ("FONTNAME",      (0, 1), (-1, 1),  "ArB"),
        ("FONTSIZE",      (0, 0), (-1, 0),  8),
        ("FONTSIZE",      (0, 1), (-1, 1),  14),
        ("TEXTCOLOR",     (0, 0), (-1, 0),  MID_GR),
        ("TEXTCOLOR",     (0, 1), (-1, 1),  PRIMARY),
        ("BACKGROUND",    (0, 0), (-1, 0),  LIGHT_PU),
        ("BACKGROUND",    (0, 1), (-1, 1),  white),
        ("ALIGN",         (0, 0), (-1, -1), "CENTER"),
        ("TOPPADDING",    (0, 0), (-1, -1), 8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
        ("BOX",           (0, 0), (-1, -1), 0.5, LIGHT_PU),
        ("INNERGRID",     (0, 0), (-1, -1), 0.5, LIGHT_PU),
    ]))
    elems.append(stats)
    elems.append(Spacer(1, 0.5 * cm))

    # Executive summary
    elems += colored_block(u"الملخص التنفيذي", st)
    summary = analysis.get("executive_summary", "")
    if summary:
        elems.append(Paragraph(ar(summary), st["body"]))
    elems.append(Spacer(1, 0.5 * cm))

    return elems


def build_competitor_page(comp, st):
    elems = [PageBreak()]

    name    = comp.get("name", "")
    website = comp.get("website", "")

    elems.append(Paragraph(u"• " + S(name), st["comp_name"]))
    if website:
        elems.append(Paragraph(website, st["label"]))
    elems.append(HRFlowable(width="100%", thickness=1, color=LIGHT_PU))
    elems.append(Spacer(1, 0.3 * cm))

    desc = comp.get("description", "")
    if desc:
        elems.append(Paragraph(ar(u"نبذة:"), st["body_bold"]))
        elems.append(Paragraph(ar(desc), st["body"]))
        elems.append(Spacer(1, 0.3 * cm))

    # Strengths / Weaknesses table
    strengths  = comp.get("strengths", [])
    weaknesses = comp.get("weaknesses", [])
    if strengths or weaknesses:
        hdr = [
            Paragraph(ar(u"نقاط القوة"), st["body_bold"]),
            Paragraph(ar(u"نقاط الضعف"), st["body_bold"]),
        ]
        rows = [hdr]
        for i in range(max(len(strengths), len(weaknesses))):
            s_txt = (u"✓ " + ar(strengths[i]))  if i < len(strengths)  else u""
            w_txt = (u"✗ " + ar(weaknesses[i])) if i < len(weaknesses) else u""
            rows.append([
                Paragraph(s_txt, st["cell"]),
                Paragraph(w_txt, st["cell"]),
            ])
        sw = Table(rows, colWidths=[8.3 * cm, 8.7 * cm])
        sw.setStyle(TableStyle([
            ("BACKGROUND",    (0, 0), (0, 0),  GREEN_BG),
            ("BACKGROUND",    (1, 0), (1, 0),  RED_BG),
            ("BACKGROUND",    (0, 1), (-1, -1), white),
            ("FONTNAME",      (0, 0), (-1, 0),  "ArB"),
            ("FONTSIZE",      (0, 0), (-1, -1), 8),
            ("TOPPADDING",    (0, 0), (-1, -1), 5),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
            ("LEFTPADDING",   (0, 0), (-1, -1), 6),
            ("RIGHTPADDING",  (0, 0), (-1, -1), 6),
            ("BOX",           (0, 0), (-1, -1), 0.5, LIGHT_PU),
            ("INNERGRID",     (0, 0), (-1, -1), 0.5, LIGHT_PU),
            ("VALIGN",        (0, 0), (-1, -1), "TOP"),
        ]))
        elems.append(sw)
        elems.append(Spacer(1, 0.4 * cm))

    for field, label in [
        ("pricing",         u"التسعير:"),
        ("marketing",       u"التسويق والسوشيال ميديا:"),
        ("reviews_summary", u"ما يقوله الجمهور:"),
    ]:
        val = comp.get(field, "")
        if val:
            elems.append(Paragraph(ar(label), st["body_bold"]))
            elems.append(Paragraph(ar(val), st["body"]))
            elems.append(Spacer(1, 0.25 * cm))

    return elems


def build_opportunities(analysis, st):
    elems = [PageBreak()]
    elems += colored_block(
        u"الفرص والتوصيات",
        st, color=SECONDARY
    )

    for i, opp in enumerate(analysis.get("opportunities", []), 1):
        title  = opp.get("title", "")
        detail = opp.get("detail", "")
        elems.append(Paragraph(
            ar(u"{0}. {1}".format(i, title)), st["body_bold"]
        ))
        if detail:
            elems.append(Paragraph(ar(detail), st["opp_body"]))
        elems.append(Spacer(1, 0.2 * cm))

    # Comparison table
    comparison = analysis.get("comparison_table", [])
    if comparison:
        elems.append(Spacer(1, 0.4 * cm))
        elems += colored_block(u"مقارنة المنافسين", st)

        headers = [
            ar(u"المنافس"),
            ar(u"التخصص"),
            ar(u"السوق"),
            ar(u"التسعير"),
            ar(u"أبرز ضعف"),
        ]
        tbl_data = [[Paragraph(h, st["cell_hdr"]) for h in headers]]
        for row in comparison:
            tbl_data.append([
                Paragraph(S(row.get("name", "")),            st["cell"]),
                Paragraph(ar(row.get("specialization", "")), st["cell"]),
                Paragraph(ar(row.get("market", "")),         st["cell"]),
                Paragraph(ar(row.get("pricing", "")),        st["cell"]),
                Paragraph(ar(row.get("main_weakness", "")),  st["cell"]),
            ])

        comp_tbl = Table(tbl_data, colWidths=[3.2*cm, 3.8*cm, 2.5*cm, 3*cm, 4.5*cm])
        comp_tbl.setStyle(TableStyle([
            ("BACKGROUND",    (0, 0), (-1, 0),  PRIMARY),
            ("TEXTCOLOR",     (0, 0), (-1, 0),  white),
            ("FONTNAME",      (0, 0), (-1, 0),  "ArB"),
            ("FONTSIZE",      (0, 0), (-1, -1), 8),
            ("ROWBACKGROUNDS",(0, 1), (-1, -1), [white, LIGHT_GR]),
            ("ALIGN",         (0, 0), (-1, -1), "CENTER"),
            ("TOPPADDING",    (0, 0), (-1, -1), 6),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ("LEFTPADDING",   (0, 0), (-1, -1), 4),
            ("RIGHTPADDING",  (0, 0), (-1, -1), 4),
            ("BOX",           (0, 0), (-1, -1), 0.5, LIGHT_PU),
            ("INNERGRID",     (0, 0), (-1, -1), 0.5, LIGHT_PU),
            ("VALIGN",        (0, 0), (-1, -1), "MIDDLE"),
        ]))
        elems.append(comp_tbl)

    return elems


def generate_pdf(output_path):
    for path, label in [(COMPANY_PROFILE_PATH, "company_profile"), (ANALYSIS_PATH, "final_analysis")]:
        if not os.path.exists(path):
            print("ERROR: {} not found at {}".format(label, path))
            exit(1)

    with open(COMPANY_PROFILE_PATH, "r", encoding="utf-8") as f:
        profile = json.load(f)
    with open(ANALYSIS_PATH, "r", encoding="utf-8") as f:
        analysis = json.load(f)

    doc = SimpleDocTemplate(
        output_path,
        pagesize=A4,
        rightMargin=2 * cm, leftMargin=2 * cm,
        topMargin=2 * cm,   bottomMargin=2 * cm,
    )

    st = styles()
    elems = []

    elems += build_cover(profile, analysis, st)

    n = len(analysis.get("competitors", []))
    elems += colored_block(
        u"تحليل المنافسين ({0} منافس)".format(n),
        st
    )

    for comp in analysis.get("competitors", []):
        elems += build_competitor_page(comp, st)

    elems += build_opportunities(analysis, st)

    # Back page
    elems.append(PageBreak())
    elems.append(Spacer(1, 9 * cm))
    elems.append(Paragraph(
        ar(u"تم إعداد هذا التقرير بواسطة نظام WAT الآلي"),
        st["footer"]
    ))
    elems.append(Paragraph(
        ar(u"تقني واعي | {0}".format(datetime.now().year)),
        st["footer"]
    ))

    doc.build(elems)
    print("PDF generated: {}".format(output_path))


def main():
    parser = argparse.ArgumentParser(description="Generate competitor analysis PDF report")
    parser.add_argument("--output", type=str, default="", help="Output PDF file path")
    args = parser.parse_args()

    date_str = datetime.now().strftime("%Y%m%d")
    output_path = args.output or "competitor_report_{}.pdf".format(date_str)
    generate_pdf(output_path)


if __name__ == "__main__":
    main()
