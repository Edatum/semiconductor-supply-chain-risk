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
with open(os.path.join(base_dir, "analysis_summary.json")) as f:
    S = json.load(f)

def pdisp(block, key="p_perm_display"):
    return block[key]

def money(v, digits=1):
    return f"${v:,.{digits}f}M"

def ratio_txt(v):
    return "n/a" if v is None else f"{v:.1f}x"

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
            "I analyzed 19 quarters of SEC filings from Qualcomm and TSMC to see how leading-edge node share lines up with margins and inventory, then stress-tested QCT fill rates with Monte Carlo simulation.",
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
add_header(s2, "01  Executive Summary", "Leading-edge foundry share rose while Qualcomm margins fell and inventory reached $8.64B", 2,
           "Sources: Qualcomm SEC Form 10-K/10-Q (CIK 0000804328) and TSMC SEC Form 6-K (CIK 0001046179), Q1 2022 to Q3 2026.")

kpis = [
    ("79%", "TSMC Advanced Share", "Nodes at 7nm and below moved from 50% in Q1 2022 to 79% in Q3 2026 on $46.72B sales."),
    ("+15.7 pp", "Margin Spread", "TSMC reached 66.41% gross margin in Q3 2026 while Qualcomm was at 50.75%."),
    ("$8.64B", "Q3 2026 QCOM Inventory", "Ending inventory reached $8.64B at 155.1 DIO after DIO peaked at 163.7 days in Q2 2026."),
    ("$1,042M", "Compound Shock Risk", "Simulated mean QCT quarterly revenue at risk under a 10-day fungible buffer when yield and OSAT shocks hit together."),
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
add_textbox(s2, 0.80, 3.88, 5.55, 0.32, "What the verified SEC filings show", size=12.5, bold=True, color=NAVY)
add_bullets(s2, 0.80, 4.26, 5.55, 2.40, [
    ("Level margin association.", "TSMC leading-edge share at 5nm and below moved against Qualcomm gross margin with r = -0.677 and permutation p = 0.001. After QoQ differencing, r = 0.326 and the pair is Possible chance."),
    ("Two inventory cycles.", "Qualcomm DIO reached 159.5 days in Q2 2023 and 163.7 days in Q2 2026. Inventory peaked at $8.64B in Q3 2026."),
    ("Automotive mix shift.", "QCT Automotive grew 5.87x from $339M to $1,989M and now represents 22.1% of QCT revenue. Handset revenue fell from $7,824M in Q4 2025 to $5,138M in Q3 2026."),
], size=9.5, space_after=7)

add_rect(s2, 6.78, 3.70, 6.00, 3.12, fill_rgb=WHITE, border_rgb=BORDER, rounded=True)
add_rect(s2, 6.78, 3.70, 0.08, 3.12, fill_rgb=NAVY, border_rgb=None)
add_textbox(s2, 7.03, 3.88, 5.55, 0.32, "What SoC Operations should protect", size=12.5, bold=True, color=NAVY)
add_bullets(s2, 7.03, 4.26, 5.55, 2.40, [
    ("Packaging delays vs yield dips.", "Under the assumed 10-day buffer, a 2 to 4 week OSAT delay creates $463.3M mean in-quarter risk versus $7.2M for an isolated yield dip (64.3x). That delay may defer revenue across quarters."),
    ("Fungible buffer changes the result.", "Expanding flagship finished-die buffer from 10 days to 20 days cuts compound mean revenue at risk by 86.3% to $142.6M."),
    ("Separate WIP from shippable stock.", "High total DIO does not by itself protect flagship launches if most inventory sits in raw wafers and allocated stock."),
], size=9.5, space_after=7)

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
    ("Missing Values", "0 missing entries across 29 columns, including RFFE", "Clean"),
    ("FY25 QCT Sum", "$38,367.0M vs $38,367.0M in Form 10-K", "Exact match"),
    ("FY26 QCT Sum", "$37,208.0M vs $37,208.0M in Form 10-K", "Exact match"),
    ("FY22 RFFE Note", "RFFE $1,160M / $1,046M / $992M in Q1-Q3 2022, then folded in", "Reconciled"),
    ("DIO Formula", "91.25-day DIO; Q3 2024 actual-days DIO 140.9 vs 131.2", "Documented"),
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
    ("01  Radiography and Audit", "I kept raw SEC files untouched, reconciled QCT sums to 10-K totals, and added FY22 RFFE so the mix equals QCT revenue."),
    ("02  Shuffle-Tested Statistics", "I used 1,000 permutations on level series and QoQ first differences. After differencing, only DIO vs QCT revenue stays Real."),
    ("03  Monte Carlo Stress Test", "I anchored 10,000 runs on the FY26 QCT baseline of $9,302M per quarter, with a 10-day fungible buffer as the base case."),
    ("04  Sensitivity Verification", "I re-ran seed 99 and varied buffer, exposure, and ramp penalty so the 64.3x ratio stays tied to the 10-day case."),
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
add_header(s5, "04  Margin Divergence", "TSMC and Qualcomm gross margins diverged to a +15.7 pp spread by Q3 2026", 5,
           "Sources: Qualcomm SEC Form 10-K/10-Q XBRL financials and TSMC Form 6-K quarterly margins, Q1 2022 to Q3 2026.")

add_rect(s5, 0.55, 1.24, 8.55, 5.58, fill_rgb=WHITE, border_rgb=BORDER, rounded=True)
s5.shapes.add_picture(os.path.join(charts_dir, "chart2_margin_divergence.png"), Inches(0.67), Inches(1.42), width=Inches(8.30))

add_rect(s5, 9.30, 1.24, 3.48, 5.58, fill_rgb=WHITE, border_rgb=BORDER, rounded=True)
add_rect(s5, 9.30, 1.24, 3.48, 0.08, fill_rgb=NAVY, border_rgb=None)
add_textbox(s5, 9.52, 1.46, 3.05, 0.32, "Shuffle-Tested Evidence", size=12.0, bold=True, color=NAVY)

stat_boxes = [
    ("r = -0.677", "p = 0.001  |  Real", "Level: TSMC <=5nm share vs Qualcomm GM. QoQ diff r = 0.326, Possible chance."),
    ("r = +0.569", "p = 0.011  |  Real", "Level: TSMC <=5nm share vs margin spread. QoQ diff r = -0.059, Possible chance."),
    ("r = +0.819", "p < 0.001  |  Real", "Level: TSMC revenue vs TSMC GM. QoQ diff r = 0.318, Possible chance."),
]
for i, (rv, pv, desc) in enumerate(stat_boxes):
    by = 1.90 + i * 1.12
    add_rect(s5, 9.52, by, 3.05, 0.98, fill_rgb=INSET_BG, border_rgb=BORDER, rounded=True)
    add_textbox(s5, 9.66, by + 0.08, 1.35, 0.30, rv, size=12.5, bold=True, color=BLUE if i == 0 else NAVY, font=FONT_MONO)
    add_textbox(s5, 11.02, by + 0.12, 1.45, 0.24, pv, size=7.8, bold=True, color=MID_BLUE, font=FONT_MONO, align=PP_ALIGN.RIGHT)
    add_textbox(s5, 9.66, by + 0.44, 2.78, 0.46, desc, size=8.6, color=SLATE, line_spacing=1.14)

add_textbox(s5, 9.52, 5.34, 3.05, 1.32,
            "In Q1 2022 Qualcomm held a 2.77 pp gross margin edge over TSMC. By Q3 2026 the spread was +15.66 pp, with TSMC at 66.41%. Level correlations can reflect shared trends and do not show that node mix caused the margin change.",
            size=8.8, color=DARK_TXT, line_spacing=1.16)

# ================= SLIDE 6: INVENTORY & DIO BULLWHIP =================
s6 = new_slide()
add_header(s6, "05  Inventory and DIO Cycle", "Qualcomm inventory reached $8.64B in Q3 2026 after two DIO peaks", 6,
           "Sources: Qualcomm SEC Form 10-K/10-Q XBRL InventoryNet and CostOfRevenue, Q1 2022 to Q3 2026. DIO uses a 91.25-day quarter.")

add_rect(s6, 0.55, 1.24, 8.55, 5.58, fill_rgb=WHITE, border_rgb=BORDER, rounded=True)
s6.shapes.add_picture(os.path.join(charts_dir, "chart3_qcom_inventory_dio_cycle.png"), Inches(0.67), Inches(1.42), width=Inches(8.30))

add_rect(s6, 9.30, 1.24, 3.48, 5.58, fill_rgb=WHITE, border_rgb=BORDER, rounded=True)
add_rect(s6, 9.30, 1.24, 3.48, 0.08, fill_rgb=BLUE, border_rgb=None)
add_textbox(s6, 9.52, 1.46, 3.05, 0.32, "Cycle and Lag Findings", size=12.0, bold=True, color=NAVY)
add_bullets(s6, 9.52, 1.88, 3.05, 3.30, [
    ("Cycle 1 in 2022 to 2023.", "Inventory rose from $4.56B to $6.93B and DIO peaked at 159.5 days in Q2 2023 while handset demand slowed."),
    ("Lower DIO in 2024 to 2025.", "DIO was 109.2 days in Q4 2025 when QCT revenue was $10.61B."),
    ("Cycle 2 in 2026.", "DIO peaked at 163.7 days in Q2 2026 with $8.379B inventory. Inventory then reached $8.64B in Q3 2026."),
    ("DIO vs QCT revenue.", "Level r = -0.758 (p = 0.001). QoQ difference r = -0.857 (p < 0.001). This pair still holds after detrending."),
], size=9.0, space_after=6)

add_rect(s6, 9.52, 5.36, 3.05, 1.24, fill_rgb=INSET_BG, border_rgb=BORDER, rounded=True)
add_textbox(s6, 9.66, 5.46, 2.78, 0.24, "Honest Lag Check (N = 18)", size=9.0, bold=True, color=NAVY, font=FONT_MONO)
add_textbox(s6, 9.66, 5.74, 2.78, 0.80, "Quarter-over-quarter lag tests at lag 1 (r = 0.258, p = 0.287) and lag 2 (r = 0.247, p = 0.335) did not pass the 95% shuffle test, so DIO is a real-time stress gauge rather than a standalone predictor.", size=8.3, color=SLATE, line_spacing=1.14)

# ================= SLIDE 7: QCT AUTOMOTIVE MIX SHIFT =================
s7 = new_slide()
add_header(s7, "06  QCT Segment Shift", "Automotive grew 5.87x to 22.1% of QCT revenue alongside the 2026 inventory rebuild", 7,
           "Sources: Qualcomm SEC Form 10-Q/10-K Disaggregated QCT Revenue Tables, Q1 2022 to Q3 2026. Q1-Q3 2022 include separately reported RFFE.")

add_rect(s7, 0.55, 1.24, 8.55, 5.58, fill_rgb=WHITE, border_rgb=BORDER, rounded=True)
s7.shapes.add_picture(os.path.join(charts_dir, "chart4_qct_mix_automotive_shift.png"), Inches(0.67), Inches(1.42), width=Inches(8.30))

add_rect(s7, 9.30, 1.24, 3.48, 5.58, fill_rgb=WHITE, border_rgb=BORDER, rounded=True)
add_rect(s7, 9.30, 1.24, 3.48, 0.08, fill_rgb=NAVY, border_rgb=None)
add_textbox(s7, 9.52, 1.46, 3.05, 0.32, "Mix Shift and Buffer Impact", size=12.0, bold=True, color=NAVY)

add_rect(s7, 9.52, 1.88, 3.05, 0.96, fill_rgb=SOFT_BLUE, border_rgb=BLUE, rounded=True)
add_textbox(s7, 9.66, 1.96, 2.78, 0.34, "5.87x  |  r = +0.773", size=13.5, bold=True, color=BLUE, font=FONT_MONO)
add_textbox(s7, 9.66, 2.34, 2.78, 0.44, "Level r = +0.773, p < 0.001. QoQ diff r = 0.323, Possible chance.", size=8.4, color=NAVY, line_spacing=1.14)

add_bullets(s7, 9.52, 3.02, 3.05, 3.60, [
    ("Handsets declined in 2026.", "Handset revenue moved from $7,824M in Q4 2025 to $5,138M in Q3 2026, or 57.0% of QCT."),
    ("Automotive scaled rapidly.", "Automotive rose from $339M to $1,989M per quarter. Q1-Q3 2022 stacks also include RFFE of $1,160M, $1,046M, and $992M."),
    ("IoT in Q3 2026.", "IoT contributed $1,888M in Q3 2026, representing 20.9% of QCT."),
    ("Inventory context.", "Automotive programs often carry AEC-Q100 qualification stock, but the 2026 inventory rebuild also coincided with the handset revenue decline."),
], size=9.0, space_after=7)

# ================= SLIDE 8: MONTE CARLO YIELD-TO-SHIP STRESS TEST =================
s8 = new_slide()
add_header(s8, "07  Monte Carlo Stress Test", "Under a 10-day buffer, OSAT delay mean risk is 64.3x the isolated yield-dip mean", 8,
           "Simulated stress test (10,000 runs, seed 42) anchored on verified FY2026 Qualcomm QCT quarterly average ($9,302M). Ratio is conditional on the 10-day buffer.")

add_rect(s8, 0.55, 1.18, 8.35, 3.18, fill_rgb=WHITE, border_rgb=BORDER, rounded=True)
s8.shapes.add_picture(os.path.join(charts_dir, "chart5_monte_carlo_yield_risk.png"), Inches(0.64), Inches(1.24), width=Inches(8.15))

add_rect(s8, 9.08, 1.18, 3.70, 3.18, fill_rgb=WHITE, border_rgb=BORDER, rounded=True)
add_rect(s8, 9.08, 1.18, 3.70, 0.08, fill_rgb=BLUE, border_rgb=None)
add_textbox(s8, 9.24, 1.32, 3.40, 0.24, "Explicit Model Assumptions", size=11.0, bold=True, color=NAVY)
add_bullets(s8, 9.24, 1.58, 3.40, 2.66, [
    ("Revenue anchor.", "FY26 QCT average of $9,302M with 65% leading-edge exposure."),
    ("10-day buffer.", "Fungible finished-die days for a flagship SKU. WIP cannot ship immediately."),
    ("Other parameters.", "Baseline yield 0.70, ramp penalty 1.4, and a 35% revenue-at-risk cap."),
    ("OSAT timing.", "A 2 to 4 week delay may defer revenue across quarters rather than permanently lose it."),
], size=8.5, space_after=5)

# Sensitivity table
add_rect(s8, 0.55, 4.48, 12.23, 2.42, fill_rgb=WHITE, border_rgb=BORDER, rounded=True)
add_textbox(s8, 0.72, 4.54, 11.90, 0.22, "Sensitivity of OSAT/yield ratio and compound mean risk", size=11.0, bold=True, color=NAVY)

sens_header = ["Case", "Buffer", "Exposure", "Ramp", "Yield $M", "OSAT $M", "OSAT/yield", "Compound $M"]
sens_rows = [sens_header]
for row in S["monte_carlo_sensitivity"]["rows"]:
    sens_rows.append([
        row["case"].replace("_", " "),
        f"{row['fungible_buffer_days']:g}d",
        f"{int(row['leading_edge_exposure']*100)}%",
        f"{row['ramp_penalty']:.1f}x",
        f"{row['yield_dip_mean_musd']:,.1f}",
        f"{row['osat_delay_mean_musd']:,.1f}",
        ratio_txt(row["osat_vs_yield_ratio"]),
        f"{row['compound_mean_musd']:,.1f}",
    ])
sens_tbl_shape = s8.shapes.add_table(len(sens_rows), 8, Inches(0.72), Inches(4.80), Inches(11.90), Inches(2.00))
sens_tbl = sens_tbl_shape.table
widths = [1.70, 1.05, 1.15, 0.95, 1.25, 1.25, 1.30, 1.55]
for i, w in enumerate(widths):
    sens_tbl.columns[i].width = Inches(w)
for r_idx, row_vals in enumerate(sens_rows):
    for c_idx, val in enumerate(row_vals):
        cell = sens_tbl.cell(r_idx, c_idx)
        cell.fill.solid()
        if r_idx == 0:
            cell.fill.fore_color.rgb = NAVY
        elif r_idx == 3:
            cell.fill.fore_color.rgb = SOFT_BLUE
        elif r_idx % 2 == 1:
            cell.fill.fore_color.rgb = INSET_BG
        else:
            cell.fill.fore_color.rgb = WHITE
        tf = cell.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER if c_idx else PP_ALIGN.LEFT
        run = p.add_run()
        run.text = val
        run.font.name = FONT_SANS
        run.font.size = Pt(9.0)
        run.font.bold = (r_idx == 0 or r_idx == 3)
        run.font.color.rgb = WHITE if r_idx == 0 else DARK_TXT

# ================= SLIDE 9: RECOMMENDATIONS & HONEST LIMITATIONS =================
s9 = new_slide()
add_header(s9, "08  Recommendations and Limits", "Three supply chain actions to protect Qualcomm QCT margins and flagship launch fill rates", 9,
           "Recommendations are presented as operational hypotheses to validate against internal SKU-level wafer and OSAT schedules.")

recs = [
    ("01", "Segment Fungible Buffers by End Market",
     "Track flagship 3nm and 2nm finished-die buffers separately from multi-quarter automotive stock. The 15 to 20 fungible-day range is a hypothesis to test against OEM launch calendars.",
     "Impact: In the 10-day vs 20-day cases, compound mean risk falls 86.3%, from $1,042.1M to $142.6M."),
    ("02", "Review OSAT and CoWoS Packaging Capacity",
     "Under the assumed 10-day buffer, a 2 to 4 week OSAT delay shows 64.3x the isolated yield-dip mean. That ratio falls to 1.9x with a 0-day buffer. A packaging delay may defer revenue across quarters.",
     "Impact: Base-case OSAT in-quarter risk is $463.3M mean and $889.4M P95."),
    ("03", "Monitor Margin Spread and DIO Together",
     "Watch the TSMC-to-Qualcomm gross margin spread (+15.66 pp in Q3 2026) with DIO above the internal 135-day benchmark. 8 of 19 quarters exceed 135 days. These are monitoring flags, not proven causal triggers.",
     "Impact: Gives operations a public-data checklist before internal ERP and OSAT logs are available."),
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
            "Public SEC filings do not split Qualcomm inventory into raw wafers, WIP, and finished goods, and foundry yields are confidential. Monte Carlo results are scenario stress tests, not accounting forecasts. After QoQ differencing, only DIO vs QCT revenue remains a clear correlation. The 120-day and 135-day DIO marks are internal benchmarks. Validating buffers with internal ERP and OSAT logs is the next step.",
            size=9.1, color=SLATE, line_spacing=1.18)

prs.save(out_pptx)
print("Saved PPTX:", out_pptx)

# Convert to PDF when LibreOffice is available so the executive deck stays in sync
import shutil, subprocess
soffice = shutil.which("soffice") or shutil.which("libreoffice")
if soffice:
    subprocess.run(
        [soffice, "--headless", "--convert-to", "pdf", "--outdir", base_dir, out_pptx],
        check=True,
    )
    print("Saved PDF:", out_pptx.replace(".pptx", ".pdf"))
else:
    print("LibreOffice not found; skipped PDF conversion")
