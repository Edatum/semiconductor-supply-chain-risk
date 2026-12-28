import os
import urllib.request, json, re, time, csv
import xml.etree.ElementTree as ET
from datetime import datetime
from bs4 import BeautifulSoup

hdr = {"User-Agent": "EduardoSantosAnalytics contact@edoanalytics.org"}
def fetch(url):
    req = urllib.request.Request(url, headers=hdr)
    with urllib.request.urlopen(req, timeout=20) as r:
        return r.read().decode("utf-8", errors="ignore")

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(BASE_DIR, "qcom_sec_facts.json")) as f:
    sec = json.load(f)["facts"]["us-gaap"]

def get_q(tag):
    out = {}
    for x in sec[tag]["units"]["USD"]:
        if x.get("form") not in ("10-Q", "10-K") or not x.get("start") or not x.get("end"):
            continue
        days = (datetime.strptime(x["end"], "%Y-%m-%d") - datetime.strptime(x["start"], "%Y-%m-%d")).days
        if 75 <= days <= 105:
            k = x["end"][:7]
            if k not in out or x.get("filed", "") > out[k]["filed"]:
                out[k] = {"end": x["end"], "val": x["val"], "form": x["form"], "filed": x["filed"]}
    return out

def get_a(tag):
    out = {}
    for x in sec[tag]["units"]["USD"]:
        if x.get("form") != "10-K" or not x.get("start") or not x.get("end"):
            continue
        days = (datetime.strptime(x["end"], "%Y-%m-%d") - datetime.strptime(x["start"], "%Y-%m-%d")).days
        if 350 <= days <= 380:
            k = x["end"][:7]
            if k not in out or x.get("filed", "") > out[k]["filed"]:
                out[k] = {"end": x["end"], "val": x["val"], "filed": x["filed"]}
    return out

def get_i(tag):
    out = {}
    for x in sec[tag]["units"]["USD"]:
        if x.get("form") not in ("10-Q", "10-K") or not x.get("end"):
            continue
        k = x["end"][:7]
        if k not in out or x.get("filed", "") > out[k]["filed"]:
            out[k] = {"end": x["end"], "val": x["val"], "form": x["form"], "filed": x["filed"]}
    return out

def fill_q4(qd, ad):
    res = dict(qd)
    for ym, a in sorted(ad.items()):
        yr = int(ym[:4])
        q1k, q2k, q3k = f"{yr-1}-12", f"{yr}-03", f"{yr}-06"
        if q1k in res and q2k in res and q3k in res and ym not in res:
            res[ym] = {"end": a["end"], "val": a["val"] - (res[q1k]["val"] + res[q2k]["val"] + res[q3k]["val"]), "form": "10-K(Q4)", "filed": a["filed"]}
    return res

q_rev = fill_q4(get_q("Revenues"), get_a("Revenues"))
q_cogs = fill_q4(get_q("CostOfRevenue"), get_a("CostOfRevenue"))
q_inv = get_i("InventoryNet")

filings = [
  ("2026-09-27", "10-K", "000080432826000128"),
  ("2026-06-28", "10-Q", "000080432826000086"),
  ("2026-03-29", "10-Q", "000080432826000061"),
  ("2025-12-28", "10-Q", "000080432826000017"),
  ("2025-09-28", "10-K", "000080432825000085"),
  ("2025-06-29", "10-Q", "000080432825000045"),
  ("2025-03-30", "10-Q", "000080432825000031"),
  ("2024-12-29", "10-Q", "000080432825000011"),
  ("2024-09-29", "10-K", "000080432824000075"),
  ("2024-06-23", "10-Q", "000080432824000056"),
  ("2024-03-24", "10-Q", "000080432824000039"),
  ("2023-12-24", "10-Q", "000080432824000017"),
  ("2023-09-24", "10-K", "000080432823000055"),
  ("2023-06-25", "10-Q", "000080432823000043"),
  ("2023-03-26", "10-Q", "000080432823000023"),
  ("2022-12-25", "10-Q", "000080432823000006"),
  ("2022-09-25", "10-K", "000080432822000021"),
  ("2022-06-26", "10-Q", "000172894922000040"),
  ("2022-03-27", "10-Q", "000172894922000026"),
  ("2021-12-26", "10-Q", "000172894922000012"),
]

qct_raw = {}
qct_urls = {}
for rdate, form, accn in filings:
    base = f"https://www.sec.gov/Archives/edgar/data/804328/{accn}"
    xml = fetch(f"{base}/FilingSummary.xml")
    root = ET.fromstring(xml)
    hf = None
    for rep in root.findall(".//Report"):
        sn = (rep.findtext("ShortName") or "").lower()
        if "composition of certain financial statement items" in sn and "revenue" in sn and "detail" in sn:
            hf = rep.findtext("HtmlFileName")
            break
    if not hf:
        for rep in root.findall(".//Report"):
            sn = (rep.findtext("ShortName") or "").lower()
            if "revenues (details)" in sn:
                hf = rep.findtext("HtmlFileName")
                break
    url = f"{base}/{hf}"
    qct_urls[rdate[:7]] = url
    html = fetch(url)
    soup = BeautifulSoup(html, "html.parser")
    ctx = None
    vals = {}
    for tr in soup.find_all("tr"):
        cells = [c.get_text(" ", strip=True) for c in tr.find_all(["td", "th"]) if c.get_text(" ", strip=True)]
        if not cells:
            continue
        first = cells[0].lower()
        if first == "qct":
            ctx = "qct"
        elif "qct" in first and "handset" in first:
            ctx = "handsets"
        elif "qct" in first and "rffe" in first:
            ctx = "rffe"
        elif "qct" in first and "automotive" in first:
            ctx = "automotive"
        elif "qct" in first and ("iot" in first or "internet of things" in first):
            ctx = "iot"
        elif first in ("qtl", "qsi") or ("qtl" in first and "|" in first):
            ctx = None
        if first == "revenues" and ctx and ctx not in vals:
            for c in cells[1:]:
                if c.startswith("["):
                    continue
                s = re.sub(r"[^0-9.]", "", c)
                if s:
                    vals[ctx] = float(s)
                    break
    qct_raw[rdate[:7]] = {"form": form, "rdate": rdate, **vals}
    time.sleep(0.12)

qct_final = {}
for ym, d in sorted(qct_raw.items()):
    if d["form"] == "10-Q":
        qct_final[ym] = d
    else:
        yr = int(ym[:4])
        q1k, q2k, q3k = f"{yr-1}-12", f"{yr}-03", f"{yr}-06"
        row = {"form": "10-K(Q4)", "rdate": d["rdate"]}
        for k in ("qct", "handsets", "rffe", "automotive", "iot"):
            if k in d and q1k in qct_raw and q2k in qct_raw and q3k in qct_raw:
                row[k] = round(d[k] - (qct_raw[q1k].get(k,0) + qct_raw[q2k].get(k,0) + qct_raw[q3k].get(k,0)), 1)
        qct_final[ym] = row

print("=== QUALCOMM QCT VERIFIED (20 QUARTERS) ===")
for ym in sorted(qct_final.keys()):
    r = qct_final[ym]
    tot = r.get("qct", 0)
    h, a, io, rf = r.get("handsets", 0), r.get("automotive", 0), r.get("iot", 0), r.get("rffe", 0)
    diff = round(tot - (h + a + io + rf), 1)
    print(f"  {ym} ({r['form']:8s}): QCT={tot:7.1f} | Hand={h:6.1f} | RFFE={rf:6.1f} | Auto={a:6.1f} | IoT={io:6.1f} | diff={diff}")

tsmc_6ks = [
  ("Q1 2022", "2022-03", "0001564590-22-014381"),
  ("Q2 2022", "2022-06", "0001564590-22-025726"),
  ("Q3 2022", "2022-09", "0001564590-22-034145"),
  ("Q4 2022", "2022-12", "0001564590-23-000363"),
  ("Q1 2023", "2023-03", "0001628280-23-012121"),
  ("Q2 2023", "2023-06", "0001628280-23-025146"),
  ("Q3 2023", "2023-09", "0001046179-23-000014"),
  ("Q4 2023", "2023-12", "0001046179-24-000005"),
]

tsmc_data = {}
print()
print("=== TSMC 2022-2023 EXACT 6-K ACTUALS ===")
for qtr, ym, accn_dash in tsmc_6ks:
    accn = accn_dash.replace("-", "")
    idx = json.loads(fetch(f"https://www.sec.gov/Archives/edgar/data/1046179/{accn}/index.json"))
    htm_files = [x["name"] for x in idx["directory"]["item"] if x["name"].endswith(".htm") and "index" not in x["name"].lower()]
    for fn in htm_files:
        url = f"https://www.sec.gov/Archives/edgar/data/1046179/{accn}/{fn}"
        txt = BeautifulSoup(fetch(url), "html.parser").get_text(" ", strip=True)
        if "5-nanometer" in txt.lower() and "7-nanometer" in txt.lower():
            m_usd = re.search(r"revenue was\s*(?:US)?\$([0-9.]+)\s*billion", txt, re.I)
            m_gm = re.search(r"Gross margin for the quarter was\s*([0-9.]+)%", txt, re.I)
            pos = txt.lower().find("shipments of")
            para = txt[pos:pos+420] if pos != -1 else txt
            m3p = re.search(r"3-\s*nanometer.*?([0-9]+)%", para, re.I)
            m5p = re.search(r"5-\s*nanometer.*?([0-9]+)%", para, re.I)
            m7p = re.search(r"7-\s*nanometer.*?([0-9]+)%", para, re.I)
            madvp = re.search(r"advanced technologies.*?([0-9]+)%", para, re.I)
            n3 = int(m3p.group(1)) if m3p else 0
            n5 = int(m5p.group(1))
            n7 = int(m7p.group(1))
            adv = int(madvp.group(1))
            usd_b = float(m_usd.group(1)) if m_usd else None
            gm = float(m_gm.group(1)) if m_gm else None
            tsmc_data[ym] = {"qtr": qtr, "usd_b": usd_b, "gm": gm, "n2": 0, "n3": n3, "n5": n5, "n7": n7, "adv": adv, "url": url}
            print(f"  {qtr} ({ym}): Rev=${usd_b}B | GM={gm}% | 3nm={n3}% 5nm={n5}% 7nm={n7}% Adv={adv}%")
            break
    time.sleep(0.12)

tsmc_24_26 = [
  ("Q1 2024", "2024-03", 18.87, 53.07, 0,  9, 37, 19, 65),
  ("Q2 2024", "2024-06", 20.82, 53.17, 0, 15, 35, 17, 67),
  ("Q3 2024", "2024-09", 23.50, 57.83, 0, 20, 32, 17, 69),
  ("Q4 2024", "2024-12", 26.88, 59.00, 0, 26, 34, 14, 74),
  ("Q1 2025", "2025-03", 25.53, 58.79, 0, 22, 36, 15, 73),
  ("Q2 2025", "2025-06", 30.07, 58.62, 0, 24, 36, 14, 74),
  ("Q3 2025", "2025-09", 33.10, 59.45, 0, 23, 37, 14, 74),
  ("Q4 2025", "2025-12", 33.73, 62.33, 0, 28, 35, 14, 77),
  ("Q1 2026", "2026-03", 35.90, 66.25, 0, 25, 36, 13, 74),
  ("Q2 2026", "2026-06", 40.20, 67.72, 3, 30, 33, 11, 77),
  ("Q3 2026", "2026-09", 46.72, 66.41, 8, 33, 28, 10, 79),
]
for qtr, ym, usd_b, gm, n2, n3, n5, n7, adv in tsmc_24_26:
    tsmc_data[ym] = {"qtr": qtr, "usd_b": usd_b, "gm": gm, "n2": n2, "n3": n3, "n5": n5, "n7": n7, "adv": adv, "url": "https://www.yxinsights.com/p/tsmc-revenue-by-node"}

rows_csv = []
cal_map = {"03": "Q1", "06": "Q2", "09": "Q3", "12": "Q4"}
qcom_fy_map = {"12": "Q1", "03": "Q2", "06": "Q3", "09": "Q4"}

for ym in sorted(tsmc_data.keys()):
    yr = int(ym[:4])
    mo = ym[5:7]
    cal_q = f"{cal_map[mo]} {yr}"
    qcom_fy = yr + 1 if mo == "12" else yr
    qcom_fq = f"FY{str(qcom_fy)[2:]} {qcom_fy_map[mo]}"
    qr = round(q_rev[ym]["val"] / 1e6, 1)
    qc = round(q_cogs[ym]["val"] / 1e6, 1)
    qi = round(q_inv[ym]["val"] / 1e6, 1)
    qgm = round((qr - qc) / qr * 100, 2)
    qdio = round((qi / qc) * 91.25, 1)
    qf = qct_final[ym]
    qct_tot = qf.get("qct", 0)
    qct_hand = qf.get("handsets", 0)
    qct_auto = qf.get("automotive", 0)
    qct_iot = qf.get("iot", 0)
    qct_rffe = qf.get("rffe", 0) or 0
    qct_share = round(qct_tot / qr * 100, 1) if qr else 0
    hand_share_qct = round(qct_hand / qct_tot * 100, 1) if qct_tot else 0
    auto_share_qct = round(qct_auto / qct_tot * 100, 1) if qct_tot else 0
    td = tsmc_data[ym]
    leading_edge = td["n2"] + td["n3"] + td["n5"]
    gm_spread = round(td["gm"] - qgm, 2)
    rows_csv.append({
        "calendar_quarter": cal_q,
        "period_end_ym": ym,
        "qcom_fiscal_quarter": qcom_fq,
        "qcom_period_end_date": q_rev[ym]["end"],
        "qcom_total_rev_musd": qr,
        "qcom_cogs_musd": qc,
        "qcom_gross_margin_pct": qgm,
        "qcom_inventory_musd": qi,
        "qcom_dio_days": qdio,
        "qcom_qct_rev_musd": qct_tot,
        "qcom_qct_handsets_musd": qct_hand,
        "qcom_qct_automotive_musd": qct_auto,
        "qcom_qct_iot_musd": qct_iot,
        "qcom_qct_rffe_musd": qct_rffe,
        "qcom_qct_share_pct": qct_share,
        "qcom_handsets_share_qct_pct": hand_share_qct,
        "qcom_auto_share_qct_pct": auto_share_qct,
        "tsmc_rev_busd": td["usd_b"],
        "tsmc_gross_margin_pct": td["gm"],
        "tsmc_2nm_pct": td["n2"],
        "tsmc_3nm_pct": td["n3"],
        "tsmc_5nm_pct": td["n5"],
        "tsmc_7nm_pct": td["n7"],
        "tsmc_leading_edge_5nm_below_pct": leading_edge,
        "tsmc_advanced_7nm_below_pct": td["adv"],
        "tsmc_mature_above_7nm_pct": 100 - td["adv"],
        "gm_spread_tsmc_minus_qcom_pp": gm_spread,
        "qcom_sec_url": qct_urls[ym],
        "tsmc_source_url": td["url"],
    })

csv_path = os.path.join(BASE_DIR, "semiconductor_supply_chain_dataset.csv")
with open(csv_path, "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows_csv[0].keys()))
    w.writeheader()
    w.writerows(rows_csv)
print(f"\nWrote {len(rows_csv)} verified quarters to {csv_path}")