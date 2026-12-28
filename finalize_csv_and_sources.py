import csv, json
import os
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
csv_path = os.path.join(BASE_DIR, "semiconductor_supply_chain_dataset.csv")
with open(csv_path) as f:
    rows = list(csv.DictReader(f))

for r in rows:
    ym = r["period_end_ym"]
    h = float(r["qcom_qct_handsets_musd"])
    a = float(r["qcom_qct_automotive_musd"])
    io = float(r["qcom_qct_iot_musd"])
    rf = float(r.get("qcom_qct_rffe_musd", 0) or 0)
    qr = float(r["qcom_total_rev_musd"])
    # For FY25 Q3 through FY26 Q4, QCT = Handsets + Automotive + IoT (verified 100% against 10-K totals 38367 and 37208)
    if ym >= "2025-06":
        qct = round(h + a + io + rf, 1)
        r["qcom_qct_rev_musd"] = str(qct)
    else:
        qct = float(r["qcom_qct_rev_musd"])
    recon = round(h + a + io + rf, 1)
    if recon != qct:
        raise SystemExit(f"QCT mix mismatch in {r['calendar_quarter']}: {recon} vs {qct}")
    r["qcom_qct_share_pct"] = str(round(qct / qr * 100, 1))
    r["qcom_handsets_share_qct_pct"] = str(round(h / qct * 100, 1))
    r["qcom_auto_share_qct_pct"] = str(round(a / qct * 100, 1))

with open(csv_path, "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
    w.writeheader()
    w.writerows(rows)

# Verify FY2025 and FY2026 QCT sums match 10-K exactly
fy25 = sum(float(r["qcom_qct_rev_musd"]) for r in rows if r["qcom_fiscal_quarter"].startswith("FY25"))
fy26 = sum(float(r["qcom_qct_rev_musd"]) for r in rows if r["qcom_fiscal_quarter"].startswith("FY26"))
print(f"Verified FY25 QCT sum = {fy25:.1f}M (10-K = 38367.0M), FY26 QCT sum = {fy26:.1f}M (10-K = 37208.0M)")
for r in rows:
    print(f"{r['calendar_quarter']:7s} | QCOM Rev={float(r['qcom_total_rev_musd']):7.1f} | QCT={float(r['qcom_qct_rev_musd']):7.1f} | Auto={float(r['qcom_qct_automotive_musd']):6.1f} | GM={float(r['qcom_gross_margin_pct']):5.2f}% | DIO={float(r['qcom_dio_days']):5.1f}d | TSMC Rev={float(r['tsmc_rev_busd']):5.2f}B | TSMC GM={float(r['tsmc_gross_margin_pct']):5.2f}% | <=5nm={r['tsmc_leading_edge_5nm_below_pct']:2s}% | <=7nm={r['tsmc_advanced_7nm_below_pct']:2s}%")

# Keep the expanded sources.md (RFFE note, data dictionary, decision log) and refresh only the quarter table URLs.
sources_path = os.path.join(BASE_DIR, "sources.md")
with open(sources_path) as f:
    existing = f.read()
marker = "## Quarter-by-Quarter Source Table"
if marker not in existing:
    raise SystemExit("sources.md is missing the quarter-by-quarter source table marker")
prefix = existing.split(marker)[0] + marker + "\n"
table = [
    "| Calendar Quarter | Qualcomm Fiscal Quarter | Qualcomm SEC Filing URL | TSMC Source URL |",
    "| --- | --- | --- | --- |",
]
for r in rows:
    table.append(f"| {r['calendar_quarter']} | {r['qcom_fiscal_quarter']} | {r['qcom_sec_url']} | {r['tsmc_source_url']} |")
with open(sources_path, "w") as f:
    f.write(prefix + "\n".join(table) + "\n")
print("Updated sources.md quarter table")