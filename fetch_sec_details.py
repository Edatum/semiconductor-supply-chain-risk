import urllib.request, json, re, time
import xml.etree.ElementTree as ET
from bs4 import BeautifulSoup

hdr = {"User-Agent": "EduardoSantosAnalytics contact@edoanalytics.org"}
def fetch(url):
    req = urllib.request.Request(url, headers=hdr)
    with urllib.request.urlopen(req, timeout=20) as r:
        return r.read().decode("utf-8", errors="ignore")

# 1. Inspect 2026-06-28 R19.htm and 2025-06-29 R20.htm
for label, accn, hf in [("2026-06-28", "000080432826000086", "R19.htm"), ("2025-06-29", "000080432825000045", "R20.htm")]:
    html = fetch(f"https://www.sec.gov/Archives/edgar/data/804328/{accn}/{hf}")
    soup = BeautifulSoup(html, "html.parser")
    print(f"=== {label} {hf} ===")
    for tr in soup.find_all("tr")[:35]:
        cells = [c.get_text(" ", strip=True) for c in tr.find_all(["td", "th"]) if c.get_text(" ", strip=True)]
        if cells:
            print("  ", " | ".join(cells[:6]))

# 2. Check TSMC SEC EDGAR 6-K filings for 2022-2023 quarterly earnings releases
tsmc_subs = json.loads(fetch("https://data.sec.gov/submissions/CIK0001046179.json"))
rec = tsmc_subs["filings"]["recent"]
print()
print("=== TSMC 6-K filings in Apr/Jul/Oct/Jan 2022-2024 ===")
for i, form in enumerate(rec["form"]):
    fd = rec["filingDate"][i]
    if form == "6-K" and "2022-04-01" <= fd <= "2024-02-01":
        mo = fd[5:7]
        day = int(fd[8:10])
        if mo in ("01", "04", "07", "10") and 12 <= day <= 22:
            print(f"  {fd} | {rec['accessionNumber'][i]} | {rec['primaryDocument'][i]}")
