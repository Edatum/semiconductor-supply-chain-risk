import os
import json
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
base_dir = BASE_DIR
charts_dir = os.path.join(base_dir, "charts")
out_pptx = os.path.join(base_dir, "Qualcomm_SoC_Supply_Chain_Yield_Risk_Eduardo_Santos.pptx")

# Build a clean 16:9 presentation from scratch so zero third-party logos or school metadata exist
prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
prs.core_properties.author = "Eduardo Santos Flores"
prs.core_properties.title = "Semiconductor Supply Chain and Foundry Yield-to-Ship Risk Analytics"
prs.core_properties.subject = "EdoAnalytics Semiconductor Analytics Portfolio"
prs.core_properties.comments = "EdoAnalytics"

blank_layout = prs.slide_layouts[6]

# BI Contraste Gris blue-only palette
BG_GRAY = RGBColor(0xE9, 0xED, 0xF0)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
SOFT_BLUE = RGBColor(0xE6, 0xF2, 0xFB)
INSET_BG = RGBColor(0xF4, 0xF7, 0xFA)
BORDER = RGBColor(0xD1, 0xDC, 0xE3)
NAVY = RGBColor(0x0F, 0x29, 0x44)
BLUE = RGBColor(0x00, 0x78, 0xD4)
MID_BLUE = RGBColor(0x00, 0x5A, 0x9E)
CYAN = RGBColor(0x3B, 0xBB, 0xD0)
SLATE = RGBColor(0x4B, 0x60, 0x70)
MUTED = RGBColor(0x64, 0x74, 0x8B)
DARK_TXT = RGBColor(0x1E, 0x29, 0x3B)

FONT_SANS = "Liberation Sans"
FONT_MONO = "Liberation Mono"

def new_slide():
    slide = prs.slides.add_slide(blank_layout)
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = BG_GRAY
    return slide

def add_rect(slide, x, y, w, h, fill_rgb=WHITE, border_rgb=BORDER, border_pt=0.75, rounded=False):
    st = MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE
    sh = slide.shapes.add_shape(st, Inches(x), Inches(y), Inches(w), Inches(h))
    sh.fill.solid()
    sh.fill.fore_color.rgb = fill_rgb
    if border_rgb is not None:
        sh.line.color.rgb = border_rgb
        sh.line.width = Pt(border_pt)
    else:
        sh.line.fill.background()
    if rounded:
        try:
            sh.adjustments[0] = 0.04
        except Exception:
            pass
    return sh

def add_textbox(slide, x, y, w, h, text, size=11, bold=False, color=DARK_TXT, font=FONT_SANS, align=PP_ALIGN.LEFT, line_spacing=1.16):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.04)
    tf.margin_right = Inches(0.04)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)
    p = tf.paragraphs[0]
    p.alignment = align
    p.line_spacing = line_spacing
    run = p.add_run()
    run.text = text
    run.font.name = font
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color
    return tb

def add_bullets(slide, x, y, w, h, items, size=10.0, color=DARK_TXT, space_after=6):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.04)
    tf.margin_right = Inches(0.04)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)
    for idx, (lead, body) in enumerate(items):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.space_after = Pt(space_after)
        p.line_spacing = 1.15
        r0 = p.add_run()
        r0.text = "•  "
        r0.font.name = FONT_SANS
        r0.font.size = Pt(size)
        r0.font.bold = True
        r0.font.color.rgb = BLUE
        if lead:
            r1 = p.add_run()
            r1.text = lead + " "
            r1.font.name = FONT_SANS
            r1.font.size = Pt(size)
            r1.font.bold = True
            r1.font.color.rgb = NAVY
        r2 = p.add_run()
        r2.text = body
        r2.font.name = FONT_SANS
        r2.font.size = Pt(size)
        r2.font.color.rgb = color
    return tb

def add_watermark_footer(slide, page_num, source_note=""):
    add_rect(slide, 0.55, 7.03, 12.23, 0.012, fill_rgb=BORDER, border_rgb=None)
    if source_note:
        add_textbox(slide, 0.55, 7.08, 8.6, 0.28, source_note, size=7.8, color=MUTED, font=FONT_SANS)
    add_textbox(slide, 9.40, 7.08, 2.50, 0.28, "EdoAnalytics", size=8.5, bold=True, color=MUTED, font=FONT_MONO, align=PP_ALIGN.RIGHT)
    add_textbox(slide, 12.00, 7.08, 0.78, 0.28, f"{page_num} / 9", size=8.5, bold=True, color=SLATE, font=FONT_MONO, align=PP_ALIGN.RIGHT)

def add_header(slide, kicker, title, page_num, source_note=""):
    add_rect(slide, 0, 0, 13.333, 0.09, fill_rgb=NAVY, border_rgb=None)
    add_textbox(slide, 0.55, 0.22, 6.5, 0.26, kicker.upper(), size=8.8, bold=True, color=BLUE, font=FONT_MONO)
    add_textbox(slide, 0.55, 0.48, 12.2, 0.52, title, size=18.0, bold=True, color=NAVY, font=FONT_SANS, line_spacing=1.08)
    add_rect(slide, 0.55, 1.04, 12.23, 0.015, fill_rgb=BORDER, border_rgb=None)
    add_watermark_footer(slide, page_num, source_note)

# ================= SLIDE 1: COVER =================
s1 = new_slide()
add_rect(s1, 0, 0, 0.42, 7.5, fill_rgb=NAVY, border_rgb=None)
add_rect(s1, 0.42, 0, 0.08, 7.5, fill_rgb=BLUE, border_rgb=None)
add_rect(s1, 0.85, 0.62, 11.95, 6.26, fill_rgb=WHITE, border_rgb=BORDER, rounded=True)

add_rect(s1, 1.25, 1.05, 4.75, 0.36, fill_rgb=SOFT_BLUE, border_rgb=BLUE, border_pt=0.75, rounded=True)
add_textbox(s1, 1.38, 1.11, 4.50, 0.26, "EdoAnalytics  |  Semiconductor Analytics Portfolio", size=9.2, bold=True, color=MID_BLUE, font=FONT_MONO)

add_textbox(s1, 1.25, 1.72, 10.9, 1.35,
            "Semiconductor Supply Chain and\nFoundry Yield-to-Ship Risk Analytics",
            size=31, bold=True, color=NAVY, line_spacing=1.12)

add_textbox(s1, 1.25, 3.22, 10.5, 0.82,
            "I analyzed 19 quarters of SEC filings from Qualcomm and TSMC to measure how leading-edge node concentration drives margin divergence and inventory waves, then stress-tested QCT fill rates with Monte Carlo simulation.",
            size=12.8, color=SLATE, line_spacing=1.25)

pills = [
    ("19 SEC Quarters", "Q1 2022 to Q3 2026 audited 10-K, 10-Q, and 6-K filings"),
    ("5 Verified Signals", "1,000-permutation shuffle tests separating real trends from noise"),
    ("10,000 MC Runs", "Yield-dip and OSAT packaging stress test on FY26 QCT baseline"),
]
for i, (t1, t2) in enumerate(pills):
    px = 1.25 + i * 3.72
    add_rect(s1, px, 4.30, 3.50, 1.05, fill_rgb=INSET_BG, border_rgb=BORDER, rounded=True)
    add_rect(s1, px, 4.30, 0.08, 1.05, fill_rgb=BLUE if i != 1 else NAVY, border_rgb=None)
    add_textbox(s1, px + 0.20, 4.44, 3.18, 0.30, t1, size=11.5, bold=True, color=NAVY, font=FONT_MONO)
    add_textbox(s1, px + 0.20, 4.78, 3.18, 0.48, t2, size=9.0, color=SLATE, line_spacing=1.15)

add_rect(s1, 1.25, 5.66, 10.95, 0.015, fill_rgb=BORDER, border_rgb=None)
add_textbox(s1, 1.25, 5.84, 7.2, 0.62, "Eduardo Santos Flores\nData Analytics Engineering  |  Supply Chain and SoC Operations Focus", size=11.0, bold=True, color=NAVY, line_spacing=1.22)
add_textbox(s1, 8.65, 5.84, 3.55, 0.62, "Python  |  SEC EDGAR  |  Monte Carlo\nDecember 2026  |  EdoAnalytics", size=9.4, color=MUTED, font=FONT_MONO, align=PP_ALIGN.RIGHT, line_spacing=1.25)

# ================= SLIDE 2: EXECUTIVE SUMMARY =================
s2 = new_slide()
add_header(s2, "01  Executive Summary", "Leading-edge foundry concentration squeezed fabless margins while inventory reached $8.64B", 2,
           "Sources: Qualcomm SEC Form 10-K/10-Q (CIK 0000804328) and TSMC SEC Form 6-K (CIK 0001046179), Q1 2022 to Q3 2026.")

kpis = [
    ("79%", "TSMC Advanced Share", "Nodes at 7nm and below climbed from 50% in Q1 2022 to 79% in Q3 2026 on $46.72B sales."),
    ("+15.7 pp", "Foundry Margin Lead", "TSMC reached 66.41% gross margin in Q3 2026 while Qualcomm compressed to 50.75%."),
    ("$8.64B", "Q3 2026 QCOM Inventory", "Ending inventory hit a 5-year high at 155.1 DIO after peaking at 163.7 DIO in Q2 2026."),
    ("$1,042M", "Compound Shock Risk", "Simulated mean QCT quarterly revenue at risk when a yield dip and OSAT delay hit together."),
]
for i, (num, lab, desc) in enumerate(kpis):
    kx = 0.55 + i * 3.11
    add_rect(s2, kx, 1.24, 2.90, 2.22, fill_rgb=WHITE, border_rgb=BORDER, rounded=True)
    add_rect(s2, kx, 1.24, 2.90, 0.08, fill_rgb=BLUE if i % 2 == 0 else NAVY, border_rgb=None)
    add_textbox(s2, kx + 0.18, 1.44, 2.54, 0.52, num, size=24, bold=True, color=BLUE if i % 2 == 0 else NAVY, font=FONT_MONO)
    add_textbox(s2, kx + 0.18, 2.02, 2.54, 0.30, lab, size=10.5, bold=True, color=NAVY)
    add_textbox(s2, kx + 0.18, 2.34, 2.54, 1.00, desc, size=9.1, color=SLATE, line_spacing=1.18)

add_rect(s2, 0.55, 3.70, 6.00, 3.12, fill_rgb=WHITE, border_rgb=BORDER, rounded=True)
add_rect(s2, 0.55, 3.70, 0.08, 3.12, fill_rgb=BLUE, border_rgb=None)
add_textbox(s2, 0.80, 3.88, 5.55, 0.32, "What the verified SEC filings prove", size=12.5, bold=True, color=NAVY)
add_bullets(s2, 0.80, 4.26, 5.55, 2.40, [
    ("Strong foundry margin shift.", "TSMC leading-edge share at 5nm and below moved against Qualcomm gross margin with r = -0.677 and permutation p = 0.001."),
    ("Two inventory bullwhip waves.", "Qualcomm DIO jumped to 159.5 days in Q2 2023 and surged again to 163.7 days in Q2 2026 as wafer costs rose."),
    ("Automotive reshaped chip mix.", "QCT Automotive grew 5.87x from $339M to $1,989M and now represents 22.1% of QCT revenue."),
], size=9.8, space_after=8)

add_rect(s2, 6.78, 3.70, 6.00, 3.12, fill_rgb=WHITE, border_rgb=BORDER, rounded=True)
add_rect(s2, 6.78, 3.70, 0.08, 3.12, fill_rgb=NAVY, border_rgb=None)
add_textbox(s2, 7.03, 3.88, 5.55, 0.32, "What SoC Operations should protect", size=12.5, bold=True, color=NAVY)
add_bullets(s2, 7.03, 4.26, 5.55, 2.40, [
    ("Packaging delays hurt more than yield dips.", "In my 10,000-run stress test, a 2 to 4 week OSAT delay creates $463M mean risk versus $7M for an isolated yield dip."),
    ("Fungible buffer drives resilience.", "Expanding flagship finished-die buffer from 10 days to 20 days cuts compound mean revenue at risk by 86.3%."),
    ("Separate WIP from shippable stock.", "High total DIO does not protect flagship launches when most inventory sits in raw wafers and automotive qualification stock."),
], size=9.8, space_after=8)

# ================= SLIDE 3: DATA AUDIT & METHODOLOGY =================
s3 = new_slide()
add_header(s3, "02  Data Audit and Method", "I audited 19 aligned SEC quarters and tested every pattern before modeling risk", 3,
           "Sources: SEC EDGAR XBRL Company Facts, Qualcomm Form 10-Q/10-K Segment Details, TSMC Form 6-K Earnings Releases.")

# Left table card
add_rect(s3, 0.55, 1.24, 6.95, 5.58, fill_rgb=WHITE, border_rgb=BORDER, rounded=True)
add_textbox(s3, 0.78, 1.42, 6.50, 0.32, "Dataset Radiography and Reconciliation Check", size=12.2, bold=True, color=NAVY)

rows_tbl = [
    ("Audit Check", "Observed Result", "Status"),
    ("Time Window", "19 calendar quarters, Q1 2022 to Q3 2026", "Verified"),
    ("Missing Values", "0 missing entries across 28 columns", "Clean"),
    ("FY25 QCT Sum", "$38,367.0M vs $38,367.0M in Form 10-K", "Exact match"),
    ("FY26 QCT Sum", "$37,208.0M vs $37,208.0M in Form 10-K", "Exact match"),
    ("FY22 RFFE Note", "RFFE reported separately before FY23 fold-in", "Documented"),
    ("DIO Formula", "(Ending Inventory / Quarterly COGS) x 91.25", "Standardized"),
    ("Industry Context", "SIA/WSTS sales $627.6B in 2024, $791.7B in 2025", "Sourced"),
]
tbl_shape = s3.shapes.add_table(len(rows_tbl), 3, Inches(0.78), Inches(1.84), Inches(6.50), Inches(4.65))
tbl = tbl_shape.table
tbl.columns[0].width = Inches(1.65)
tbl.columns[1].width = Inches(3.60)
tbl.columns[2].width = Inches(1.25)

for r_idx, row_vals in enumerate(rows_tbl):
    for c_idx, val in enumerate(row_vals):
        cell = tbl.cell(r_idx, c_idx)
        cell.fill.solid()
        if r_idx == 0:
            cell.fill.fore_color.rgb = NAVY
        elif r_idx % 2 == 1:
            cell.fill.fore_color.rgb = INSET_BG
        else:
            cell.fill.fore_color.rgb = WHITE
        tf = cell.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.LEFT if c_idx < 2 else PP_ALIGN.CENTER
        run = p.add_run()
        run.text = val
        run.font.name = FONT_MONO if (r_idx > 0 and c_idx == 2) else FONT_SANS
        run.font.size = Pt(9.2 if r_idx == 0 else 8.9)
        run.font.bold = (r_idx == 0 or c_idx == 0 or c_idx == 2)
        run.font.color.rgb = WHITE if r_idx == 0 else (BLUE if c_idx == 2 else DARK_TXT)

# Right 4-stage EdoAnalyst pipeline cards
add_rect(s3, 7.72, 1.24, 5.06, 5.58, fill_rgb=WHITE, border_rgb=BORDER, rounded=True)
add_textbox(s3, 7.95, 1.42, 4.60, 0.32, "Four-Stage Analytical Workflow", size=12.2, bold=True, color=NAVY)

stages = [
    ("01  Radiography and Audit", "I kept raw SEC files untouched, reconciled quarterly QCT sums to 10-K totals, and logged the FY22 RFFE reclassification."),
    ("02  Shuffle-Tested Statistics", "I set rules before running numbers and used 1,000 random permutations per pair to verify real signals on N = 19 quarters."),
    ("03  Monte Carlo Stress Test", "I anchored 10,000 simulation runs on the real FY26 QCT baseline of $9,302M per quarter to quantify yield and OSAT risk."),
    ("04  Sensitivity Verification", "I re-ran the simulation with a second seed and tested a 20-day fungible buffer so every assumption stays transparent."),
]
for i, (st_t, st_b) in enumerate(stages):
    sy = 1.88 + i * 1.18
    add_rect(s3, 7.95, sy, 4.60, 1.04, fill_rgb=INSET_BG, border_rgb=BORDER, rounded=True)
    add_rect(s3, 7.95, sy, 0.08, 1.04, fill_rgb=BLUE if i % 2 == 0 else NAVY, border_rgb=None)
    add_textbox(s3, 8.15, sy + 0.10, 4.28, 0.26, st_t, size=10.2, bold=True, color=NAVY, font=FONT_MONO)
    add_textbox(s3, 8.15, sy + 0.38, 4.28, 0.60, st_b, size=8.9, color=SLATE, line_spacing=1.15)

# ================= SLIDE 4: TSMC NODE CONCENTRATION =================
s4 = new_slide()
add_header(s4, "03  Foundry Concentration", "TSMC leading-edge nodes climbed from 20% to 69% of wafer sales as 2nm entered volume", 4,
           "Sources: TSMC SEC Form 6-K quarterly earnings releases (Q1 2022 to Q4 2023) and YX Insights Form 6-K dataset (Q1 2024 to Q3 2026).")

add_rect(s4, 0.55, 1.24, 8.55, 5.58, fill_rgb=WHITE, border_rgb=BORDER, rounded=True)
s4.shapes.add_picture(os.path.join(charts_dir, "chart1_tsmc_node_concentration.png"), Inches(0.67), Inches(1.42), width=Inches(8.30))

add_rect(s4, 9.30, 1.24, 3.48, 5.58, fill_rgb=WHITE, border_rgb=BORDER, rounded=True)
add_rect(s4, 9.30, 1.24, 3.48, 0.08, fill_rgb=BLUE, border_rgb=None)
add_textbox(s4, 9.52, 1.46, 3.05, 0.32, "Key Foundry Takeaways", size=12.0, bold=True, color=NAVY)
add_bullets(s4, 9.52, 1.88, 3.05, 3.35, [
    ("3nm became the #1 node.", "3nm grew from 6% in Q3 2023 to 33% of wafer revenue in Q3 2026, passing 5nm at 28%."),
    ("2nm started ramping fast.", "TSMC first reported 2nm at 3% in Q2 2026 and reached 8% in Q3 2026."),
    ("Mature share shrank.", "Nodes older than 7nm dropped from 50% in Q1 2022 to 21% in Q3 2026."),
    ("Scale multiplied.", "Quarterly revenue rose 2.66x from $17.57B to $46.72B as AI and mobile competed for EUV capacity."),
], size=9.4, space_after=8)

add_rect(s4, 9.52, 5.42, 3.05, 1.15, fill_rgb=SOFT_BLUE, border_rgb=BLUE, rounded=True)
add_textbox(s4, 9.66, 5.52, 2.78, 0.26, "SoC Supply Implication", size=9.5, bold=True, color=MID_BLUE, font=FONT_MONO)
add_textbox(s4, 9.66, 5.80, 2.78, 0.72, "Because 79% of TSMC sales now sit in advanced nodes, flagship Snapdragon ramps share tight EUV and CoWoS capacity with AI accelerators.", size=8.7, color=DARK_TXT, line_spacing=1.15)

# ================= SLIDE 5: MARGIN DIVERGENCE =================
s5 = new_slide()
add_header(s5, "04  Margin Divergence", "Foundry pricing power widened the TSMC-to-Qualcomm margin spread to +15.7 pp", 5,
           "Sources: Qualcomm SEC Form 10-K/10-Q XBRL financials and TSMC Form 6-K quarterly margins, Q1 2022 to Q3 2026.")

add_rect(s5, 0.55, 1.24, 8.55, 5.58, fill_rgb=WHITE, border_rgb=BORDER, rounded=True)
s5.shapes.add_picture(os.path.join(charts_dir, "chart2_margin_divergence.png"), Inches(0.67), Inches(1.42), width=Inches(8.30))

add_rect(s5, 9.30, 1.24, 3.48, 5.58, fill_rgb=WHITE, border_rgb=BORDER, rounded=True)
add_rect(s5, 9.30, 1.24, 3.48, 0.08, fill_rgb=NAVY, border_rgb=None)
add_textbox(s5, 9.52, 1.46, 3.05, 0.32, "Shuffle-Tested Evidence", size=12.0, bold=True, color=NAVY)

stat_boxes = [
    ("r = -0.677", "p = 0.001  |  Real", "TSMC <=5nm share vs Qualcomm Gross Margin"),
    ("r = +0.569", "p = 0.011  |  Real", "TSMC <=5nm share vs Margin Spread"),
    ("r = +0.819", "p = 0.000  |  Real", "TSMC Quarterly Revenue vs TSMC Gross Margin"),
]
for i, (rv, pv, desc) in enumerate(stat_boxes):
    by = 1.90 + i * 1.12
    add_rect(s5, 9.52, by, 3.05, 0.98, fill_rgb=INSET_BG, border_rgb=BORDER, rounded=True)
    add_textbox(s5, 9.66, by + 0.08, 1.35, 0.30, rv, size=12.5, bold=True, color=BLUE if i == 0 else NAVY, font=FONT_MONO)
    add_textbox(s5, 11.02, by + 0.12, 1.45, 0.24, pv, size=7.8, bold=True, color=MID_BLUE, font=FONT_MONO, align=PP_ALIGN.RIGHT)
    add_textbox(s5, 9.66, by + 0.44, 2.78, 0.46, desc, size=8.6, color=SLATE, line_spacing=1.14)

add_textbox(s5, 9.52, 5.34, 3.05, 1.32,
            "In Q1 2022 Qualcomm held a 2.77 pp gross margin edge over TSMC. By Q3 2026 the spread flipped to +15.66 pp in favor of TSMC as 3nm and 2nm wafer pricing lifted foundry margins to 66.41%.",
            size=9.1, color=DARK_TXT, line_spacing=1.18)

# ================= SLIDE 6: INVENTORY & DIO BULLWHIP =================
s6 = new_slide()
add_header(s6, "05  Inventory and DIO Cycle", "Qualcomm hit two inventory bullwhip waves reaching $8.64B and 155.1 DIO in Q3 2026", 6,
           "Sources: Qualcomm SEC Form 10-K/10-Q XBRL InventoryNet and CostOfRevenue, Q1 2022 to Q3 2026.")

add_rect(s6, 0.55, 1.24, 8.55, 5.58, fill_rgb=WHITE, border_rgb=BORDER, rounded=True)
s6.shapes.add_picture(os.path.join(charts_dir, "chart3_qcom_inventory_dio_cycle.png"), Inches(0.67), Inches(1.42), width=Inches(8.30))

add_rect(s6, 9.30, 1.24, 3.48, 5.58, fill_rgb=WHITE, border_rgb=BORDER, rounded=True)
add_rect(s6, 9.30, 1.24, 3.48, 0.08, fill_rgb=BLUE, border_rgb=None)
add_textbox(s6, 9.52, 1.46, 3.05, 0.32, "Cycle and Lag Findings", size=12.0, bold=True, color=NAVY)
add_bullets(s6, 9.52, 1.88, 3.05, 3.30, [
    ("Wave 1 in 2022 to 2023.", "Inventory climbed from $4.56B to $6.93B and DIO peaked at 159.5 days in Q2 2023 when handset demand slowed."),
    ("Recovery in 2024 to 2025.", "DIO normalized to 109.2 days in Q4 2025 as QCT revenue hit a record $10.61B."),
    ("Wave 2 in 2026.", "Inventory jumped to $8.64B in Q3 2026 and DIO reached 163.7 days in Q2 2026."),
    ("Strong level link.", "DIO moves inversely with QCT revenue at r = -0.758 and p = 0.001."),
], size=9.2, space_after=7)

add_rect(s6, 9.52, 5.36, 3.05, 1.24, fill_rgb=INSET_BG, border_rgb=BORDER, rounded=True)
add_textbox(s6, 9.66, 5.46, 2.78, 0.24, "Honest Lag Check (N = 18)", size=9.0, bold=True, color=NAVY, font=FONT_MONO)
add_textbox(s6, 9.66, 5.74, 2.78, 0.80, "Quarter-over-quarter lag tests at lag 1 (r = 0.258, p = 0.287) and lag 2 (r = 0.247, p = 0.335) did not pass the 95% shuffle test, so DIO is a real-time stress gauge rather than a standalone predictor.", size=8.3, color=SLATE, line_spacing=1.14)

# ================= SLIDE 7: QCT AUTOMOTIVE MIX SHIFT =================
s7 = new_slide()
add_header(s7, "06  QCT Segment Shift", "Automotive grew 5.9x to 22.1% of QCT revenue and explains part of the inventory build", 7,
           "Sources: Qualcomm SEC Form 10-Q/10-K Disaggregated QCT Revenue Tables, Q1 2022 to Q3 2026.")

add_rect(s7, 0.55, 1.24, 8.55, 5.58, fill_rgb=WHITE, border_rgb=BORDER, rounded=True)
s7.shapes.add_picture(os.path.join(charts_dir, "chart4_qct_mix_automotive_shift.png"), Inches(0.67), Inches(1.42), width=Inches(8.30))

add_rect(s7, 9.30, 1.24, 3.48, 5.58, fill_rgb=WHITE, border_rgb=BORDER, rounded=True)
add_rect(s7, 9.30, 1.24, 3.48, 0.08, fill_rgb=NAVY, border_rgb=None)
add_textbox(s7, 9.52, 1.46, 3.05, 0.32, "Mix Shift and Buffer Impact", size=12.0, bold=True, color=NAVY)

add_rect(s7, 9.52, 1.88, 3.05, 0.96, fill_rgb=SOFT_BLUE, border_rgb=BLUE, rounded=True)
add_textbox(s7, 9.66, 1.96, 2.78, 0.34, "5.87x  |  r = +0.773", size=13.5, bold=True, color=BLUE, font=FONT_MONO)
add_textbox(s7, 9.66, 2.34, 2.78, 0.44, "QCT Automotive vs Ending Inventory (p = 0.000, verified Real)", size=8.6, color=NAVY, line_spacing=1.14)

add_bullets(s7, 9.52, 3.02, 3.05, 3.60, [
    ("Handsets moderated.", "Handset revenue moved from $7.82B in Q4 2025 to $5.14B in Q3 2026, dropping to 57.0% of QCT."),
    ("Automotive scaled rapidly.", "Snapdragon Ride and Digital Cockpit lifted Automotive from $339M to $1,989M per quarter."),
    ("IoT stayed steady.", "IoT contributed $1,888M in Q3 2026, representing 20.9% of QCT."),
    ("Operational consequence.", "Automotive SoCs require AEC-Q100 qualification and multi-quarter safety buffers, structurally raising baseline DIO."),
], size=9.2, space_after=8)

# ================= SLIDE 8: MONTE CARLO YIELD-TO-SHIP STRESS TEST =================
s8 = new_slide()
add_header(s8, "07  Monte Carlo Stress Test", "OSAT packaging delays threaten 64x more mean QCT revenue than isolated yield dips", 8,
           "Simulated stress test (10,000 runs, seed 42) anchored on verified FY2026 Qualcomm QCT quarterly average ($9,302M).")

add_rect(s8, 0.55, 1.24, 9.05, 4.35, fill_rgb=WHITE, border_rgb=BORDER, rounded=True)
s8.shapes.add_picture(os.path.join(charts_dir, "chart5_monte_carlo_yield_risk.png"), Inches(0.66), Inches(1.36), width=Inches(8.83))

# Right assumptions + sensitivity card
add_rect(s8, 9.80, 1.24, 2.98, 4.35, fill_rgb=WHITE, border_rgb=BORDER, rounded=True)
add_rect(s8, 9.80, 1.24, 2.98, 0.08, fill_rgb=BLUE, border_rgb=None)
add_textbox(s8, 9.98, 1.44, 2.62, 0.30, "Explicit Model Assumptions", size=11.0, bold=True, color=NAVY)
add_bullets(s8, 9.98, 1.80, 2.62, 3.65, [
    ("Real revenue anchor.", "FY26 QCT average of $9,302M per quarter with 65% leading-edge exposure."),
    ("Tight launch buffer.", "10 fungible finished-die days for a flagship SKU, since WIP wafers cannot ship immediately."),
    ("Seed check passed.", "Seed 99 reproduced compound mean risk within 0.0% ($1,042.1M)."),
    ("20-day sensitivity.", "Doubling fungible buffer cuts compound mean risk by 86.3% to $142.6M."),
], size=8.9, space_after=7)

# Bottom summary strip across full width
add_rect(s8, 0.55, 5.76, 12.23, 1.08, fill_rgb=WHITE, border_rgb=BORDER, rounded=True)
add_rect(s8, 0.55, 5.76, 0.08, 1.08, fill_rgb=NAVY, border_rgb=None)
strip_items = [
    ("Foundry Yield Dip (3 to 8 pp)", "$7M mean  |  $62M P95", "99.9% fill rate. Mostly absorbed by a 10-day buffer."),
    ("OSAT / CoWoS Delay (2 to 4 wk)", "$463M mean  |  $889M P95", "95.0% fill rate. Packaging bottlenecks drive immediate misses."),
    ("Compound Shock (Yield + Delay)", "$1,042M mean  |  $1,567M P95", "88.8% fill rate and 20.2 buffer days consumed on average."),
]
for i, (st1, st2, st3) in enumerate(strip_items):
    sx = 0.82 + i * 3.98
    add_textbox(s8, sx, 5.86, 3.80, 0.24, st1, size=9.2, bold=True, color=NAVY)
    add_textbox(s8, sx, 6.12, 3.80, 0.24, st2, size=10.2, bold=True, color=BLUE, font=FONT_MONO)
    add_textbox(s8, sx, 6.38, 3.80, 0.36, st3, size=8.3, color=SLATE, line_spacing=1.12)

# ================= SLIDE 9: RECOMMENDATIONS & HONEST LIMITATIONS =================
s9 = new_slide()
add_header(s9, "08  Recommendations and Limits", "Three supply chain actions to protect Qualcomm QCT margins and flagship launch fill rates", 9,
           "Recommendations are presented as operational hypotheses to validate against internal SKU-level wafer and OSAT schedules.")

recs = [
    ("01", "Segment Fungible Buffers by End Market",
     "Stop tracking one blended DIO target across QCT. Separate flagship 3nm and 2nm finished-die buffers (targeting 15 to 20 fungible days ahead of OEM launches) from multi-quarter Automotive AEC-Q100 safety stock.",
     "Impact: Cuts simulated compound launch risk by up to 86% while preventing handset overbuilds."),
    ("02", "De-Risk OSAT and CoWoS Packaging First",
     "Because 2 to 4 week packaging delays cause 64x more mean revenue loss than isolated wafer yield dips, prioritize dual-qualified OSAT test capacity and CoWoS slot reservations 2 quarters before 2nm volume ramps.",
     "Impact: Protects $463M to $889M per quarter in peak flagship QCT shipments."),
    ("03", "Tie Foundry Wafer Commits to Margin Triggers",
     "Monitor the TSMC-to-Qualcomm gross margin spread (+15.7 pp in Q3 2026) alongside DIO above 135 days as an executive trigger to rebalance take-or-pay wafer commitments and multi-source mature RF and IoT nodes.",
     "Impact: Defends QCT gross margin as 2nm wafer pricing scales across 2027."),
]
for i, (num, title, body, imp) in enumerate(recs):
    rx = 0.55 + i * 4.14
    add_rect(s9, rx, 1.26, 3.94, 4.02, fill_rgb=WHITE, border_rgb=BORDER, rounded=True)
    add_rect(s9, rx, 1.26, 3.94, 0.08, fill_rgb=BLUE if i != 1 else NAVY, border_rgb=None)
    add_rect(s9, rx + 0.20, 1.50, 0.52, 0.36, fill_rgb=SOFT_BLUE, border_rgb=BLUE, rounded=True)
    add_textbox(s9, rx + 0.20, 1.54, 0.52, 0.28, num, size=10.5, bold=True, color=BLUE, font=FONT_MONO, align=PP_ALIGN.CENTER)
    add_textbox(s9, rx + 0.82, 1.48, 2.95, 0.46, title, size=11.0, bold=True, color=NAVY, line_spacing=1.10)
    add_textbox(s9, rx + 0.20, 2.08, 3.54, 2.00, body, size=9.4, color=DARK_TXT, line_spacing=1.20)
    add_rect(s9, rx + 0.20, 4.24, 3.54, 0.86, fill_rgb=INSET_BG, border_rgb=BORDER, rounded=True)
    add_textbox(s9, rx + 0.32, 4.32, 3.30, 0.72, imp, size=8.6, bold=True, color=MID_BLUE, line_spacing=1.16)

# Honest limitations box at bottom
add_rect(s9, 0.55, 5.52, 12.23, 1.32, fill_rgb=WHITE, border_rgb=BORDER, rounded=True)
add_rect(s9, 0.55, 5.52, 0.08, 1.32, fill_rgb=SLATE, border_rgb=None)
add_textbox(s9, 0.80, 5.64, 11.75, 0.26, "Honest Limitations and What Public SEC Data Cannot See", size=10.5, bold=True, color=NAVY)
add_textbox(s9, 0.80, 5.94, 11.75, 0.82,
            "Public SEC filings do not break down Qualcomm inventory into raw wafers, WIP, and finished goods, and foundry wafer yields per node are confidential. Because of that, the Monte Carlo numbers are scenario stress tests rather than accounting forecasts, and 19 quarters are enough to verify structural correlations but too short to prove multi-quarter lag causality. Validating these thresholds with internal ERP and OSAT lead-time logs is the next step.",
            size=9.1, color=SLATE, line_spacing=1.18)

prs.save(out_pptx)
print("Saved PPTX:", out_pptx)
