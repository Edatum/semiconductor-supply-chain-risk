import os
import urllib.request, json, re, time
import xml.etree.ElementTree as ET
from bs4 import BeautifulSoup

hdr = {"User-Agent": "EduardoSantosAnalytics contact@edoanalytics.org"}
def fetch(url):
    req = urllib.request.Request(url, headers=hdr)
    with urllib.request.urlopen(req, timeout=20) as r:
        return r.read().decode("utf-8", errors="ignore")

# --- PART 1: Qualcomm QCT Revenues + QCT EBT for all 6 missing/new filings ---
q_filings = [
  ('2026-09-27', '10-K', '000080432826000128'),
  ('2026-06-28', '10-Q', '000080432826000086'),
  ('2026-03-29', '10-Q', '000080432826000061'),
  ('2025-12-28', '10-Q', '000080432826000017'),
  ('2025-09-28', '10-K', '000080432825000085'),
  ('2023-06-25', '10-Q', '000080432823000043'),
]

print("=== QUALCOMM MISSING QCT FILINGS ===")
qct_extra = {}
for rdate, form, accn in q_filings:
    base = f"https://www.sec.gov/Archives/edgar/data/804328/{accn}"
    xml = fetch(f"{base}/FilingSummary.xml")
    root = ET.fromstring(xml)
    hf = None
    for rep in root.findall(".//Report"):
        sn = (rep.findtext("ShortName") or "").lower()
        if "segment" in sn and "table" in sn:
            hf = rep.findtext("HtmlFileName")
            break
    html = fetch(f"{base}/{hf}")
    soup = BeautifulSoup(html, "html.parser")
    text = soup.get_text(" ", strip=True)
    # Find QCT: Revenues $ X,XXX or QCT $ X,XXX
    m1 = re.search(r"QCT:s*Revenuess*$s*([0-9,]+)", text)
    m2 = re.search(r"Revenuess+QCTs*$s*([0-9,]+)", text)
    val = float((m1 or m2).group(1).replace(",", "")) if (m1 or m2) else None
    print(f"  {rdate} ({form}) {hf}: QCT={val}")
    qct_extra[rdate] = {"form": form, "accn": accn, "qct": val}
    time.sleep(0.15)

# Also check QCT Handsets/Automotive/IoT in 2026-09-27 10-K R44.htm (Revenues Details)
print()
print("=== CHECKING QCOM 2026 10-K R44.htm FOR HANDSETS/AUTO/IOT ===")
html44 = fetch("https://www.sec.gov/Archives/edgar/data/804328/000080432826000128/R44.htm")
soup44 = BeautifulSoup(html44, "html.parser")
for tr in soup44.find_all("tr")[:25]:
    cells = [c.get_text(" ", strip=True) for c in tr.find_all(["td", "th"]) if c.get_text(" ", strip=True)]
    if cells:
        print("  ", " | ".join(cells[:5]))

# --- PART 2: TSMC 2022-2023 Form 6-K Quarterly Node Shares & USD Revenue ---
print()
print("=== TSMC 2022-2023 SEC FORM 6-K EARNINGS RELEASES ===")
tsmc_6ks = [
  ("Q4 2023", "2024-01-18", "0001046179-24-000005"),
  ("Q3 2023", "2023-10-19", "0001046179-23-000014"),
  ("Q2 2023", "2023-07-20", "0001628280-23-025146"),
  ("Q1 2023", "2023-04-20", "0001628280-23-012121"),
  ("Q4 2022", "2023-01-12", "0001564590-23-000363"),
  ("Q3 2022", "2022-10-13", "0001564590-22-034145"),
  ("Q2 2022", "2022-07-14", "0001564590-22-025726"),
  ("Q1 2022", "2022-04-14", "0001564590-22-014381"),
]

tsmc_parsed = {}
for qtr, fd, accn_dash in tsmc_6ks:
    accn = accn_dash.replace("-", "")
    idx_url = f"https://www.sec.gov/Archives/edgar/data/1046179/{accn}/index.json"
    try:
        idx = json.loads(fetch(idx_url))
        items = idx["directory"]["item"]
        # find exhibit 99.1 or main htm
        htm_files = [x["name"] for x in items if x["name"].endswith(".htm") and "index" not in x["name"].lower()]
        found = None
        for fn in htm_files:
            txt = BeautifulSoup(fetch(f"https://www.sec.gov/Archives/edgar/data/1046179/{accn}/{fn}"), "html.parser").get_text(" ", strip=True)
            if "5-nanometer" in txt.lower() and "7-nanometer" in txt.lower():
                # extract sentences with nanometer and US$ billion
                m_usd = re.search(r"US\$([0-9.]+)\s*billion", txt)
                m_gm = re.search(r"gross margin.*?was\s*([0-9.]+)%", txt, re.I)
                m_3 = re.search(r"3-nanometer.*?accounted for\s*([0-9]+)%", txt, re.I)
                m_5 = re.search(r"5-nanometer.*?accounted for\s*([0-9]+)%", txt, re.I)
                m_7 = re.search(r"7-nanometer.*?accounted for\s*([0-9]+)%", txt, re.I)
                m_adv = re.search(r"advanced technologies.*?accounted for\s*([0-9]+)%", txt, re.I)
                # also grab snippet around 5-nanometer
                pos = txt.lower().find("5-nanometer")
                snip = txt[max(0, pos-120):pos+260]
                found = {
                    "file": fn,
                    "url": f"https://www.sec.gov/Archives/edgar/data/1046179/{accn}/{fn}",
                    "usd_b": float(m_usd.group(1)) if m_usd else None,
                    "gm": float(m_gm.group(1)) if m_gm else None,
                    "n3": int(m_3.group(1)) if m_3 else 0,
                    "n5": int(m_5.group(1)) if m_5 else None,
                    "n7": int(m_7.group(1)) if m_7 else None,
                    "adv": int(m_adv.group(1)) if m_adv else None,
                    "snip": snip
                }
                break
        if found:
            print(f"  {qtr} ({fd}): USD={found['usd_b']}B | GM={found['gm']}% | 3nm={found['n3']}% 5nm={found['n5']}% 7nm={found['n7']}% Adv={found['adv']}%")
            print(f"    SNIP: {found['snip']}")
            tsmc_parsed[qtr] = found
        else:
            print(f"  {qtr} ({fd}): no 5-nanometer text in {htm_files}")
    except Exception as e:
        print(f"  {qtr} ({fd}): ERR {e}")
    time.sleep(0.15)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(BASE_DIR, "sec_extra_parsed.json"), "w") as f:
    json.dump({"qct_extra": qct_extra, "tsmc_22_23": tsmc_parsed}, f, indent=2)
