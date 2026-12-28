# Semiconductor Supply Chain & Foundry Yield-to-Ship Risk Analytics (Qualcomm QCT & TSMC)

A 19-quarter reconciliation of official SEC filings linking TSMC's leading-edge node concentration to Qualcomm margins and inventory cycles, with a Monte Carlo stress test of yield-to-ship risk.

**Decision this analysis enables:** which supply risks deserve buffer and dual-sourcing attention, by showing where margin pressure and inventory build-up coincide with foundry concentration, and which disruption scenario puts the most quarterly revenue at risk.

**[View Visual Case Study in Notion](https://app.notion.com/p/443713db3510817288e7d2c43c0a899e)** · **[Full EdoAnalytics Portfolio](https://app.notion.com/p/43a713db3510814eb1dae7df923ae284)**

---

## Headline KPIs

| KPI | Definition | Calculation base | Verified value | Source |
| --- | --- | --- | --- | --- |
| TSMC leading-edge share | Share of TSMC wafer revenue from 5nm and below | 19 quarters, Q1 2022 → Q3 2026 | **20% → 69%** | [analysis_summary.json](analysis_summary.json) → tsmc_lead_start / tsmc_lead_latest |
| Gross-margin spread | TSMC gross margin minus Qualcomm gross margin, in percentage points | Same 19 quarters | **-2.77 pp → +15.66 pp** | analysis_summary.json → gm_spread_start / gm_spread_latest |
| Qualcomm DIO | Days inventory outstanding, latest quarter, with the range across the period | Same 19 quarters | **155.1 days** (range 89.4-163.7) | analysis_summary.json → qcom_dio_latest |
| Compound-shock revenue at risk | Mean quarterly QCT revenue at risk when a foundry yield dip and an OSAT/CoWoS delay happen together | 10,000 Monte Carlo scenarios anchored on FY2026 average quarterly QCT revenue of USD 9,302M | **USD 1,042.1M** (P95 USD 1,567.1M) | analysis_summary.json → monte_carlo_main |

## Business and Engineering Problem

Fabless chip companies depend on a small number of leading-edge foundries and packaging partners. This project asks how TSMC's shift toward advanced nodes shows up in Qualcomm's gross margin, inventory, and DIO, and how much quarterly revenue would be at risk under foundry yield dips and packaging delays.

**Data.** [semiconductor_supply_chain_dataset.csv](semiconductor_supply_chain_dataset.csv) has 19 consecutive quarters from Q1 2022 through Q3 2026 and no missing values. It is built from SEC EDGAR XBRL company facts and 10-K/10-Q segment tables for Qualcomm (CIK 0000804328), TSMC SEC Form 6-K releases (CIK 0001046179), and published compilations of those releases. Quarter-by-quarter URLs are in [sources.md](sources.md).

## Observed Findings

- TSMC's advanced-node (7nm and below) share rose from 50% to 79%, while Qualcomm's gross margin fell from 58.37% to 50.75% and TSMC's latest gross margin was 66.41%.
- Qualcomm automotive revenue grew from USD 339M to USD 1,989M (5.87x).
- Correlations checked with 1,000 permutations (all five rated "Real"):
  - TSMC leading-edge share vs. Qualcomm gross margin: Pearson r = -0.677 (permutation p = 0.001)
  - TSMC leading-edge share vs. margin spread: r = 0.569 (p = 0.011)
  - TSMC revenue vs. TSMC gross margin: r = 0.819
  - Qualcomm automotive revenue vs. inventory: r = 0.773
  - Qualcomm DIO vs. QCT revenue: r = -0.758 (p = 0.001)
- These are correlations across 19 quarters. They do not establish that node concentration causes the margin changes.
- Monte Carlo results by scenario (mean / P95 revenue at risk): baseline USD 0.0M / 0.0M; foundry yield dip of 3-8 pp USD 7.2M / 62.3M; OSAT/CoWoS delay of 2-4 weeks USD 463.3M / 889.4M; compound shock USD 1,042.1M / 1,567.1M.
- With a 20-day buffer, the compound shock falls to USD 142.6M mean revenue at risk (P95 USD 547.7M).

![TSMC advanced node concentration climbed from 50% to 79%](charts/chart1_tsmc_node_concentration.png)

![Monte Carlo yield-to-ship risk across 10,000 scenarios](charts/chart5_monte_carlo_yield_risk.png)

## Scope, Assumptions & Limitations (What This Analysis Does Not Say)

**Observed facts.** All KPI values come from analysis_summary.json, which is reproduced exactly by re-running [analyze_supply_chain.py](analyze_supply_chain.py).

**Assumptions (scenario design).**
- The Monte Carlo shock sizes (yield dip of 3-8 pp, packaging delay of 2-4 weeks), buffer levels, and revenue conversion are analyst scenario assumptions, not observed disruption records.
- Revenue at risk is anchored on FY2026 average quarterly QCT revenue.

**What the data does not contain.**
- Inventory split into raw wafers, WIP, and finished goods.
- Foundry yields per node, which are confidential.
- Contract terms such as take-or-pay wafer commitments.

**Method caveats.**
- 19 quarterly observations is a small sample for correlation analysis.
- Lag relationships between DIO and QCT growth were tested and rated "Possible chance", so they are not presented as findings.
- Correlation is not causation: pricing, product mix, and the industry cycle can move margins at the same time.

**Hypotheses to test, not guaranteed outcomes.** Tracking the margin spread and DIO as early-warning indicators, holding larger finished-goods buffers for automotive programs, and dual-qualifying packaging capacity are hypotheses to validate against internal ERP and OSAT schedules.

## Repository Structure

~~~text
semiconductor-supply-chain-risk/
├── README.md
├── semiconductor_supply_chain_analytics.ipynb   # Executed analysis notebook with outputs
├── analyze_supply_chain.py                     # Correlations, permutation tests, Monte Carlo, charts
├── build_dataset.py                            # Builds the quarterly dataset from SEC extracts
├── extract_all_sec.py                          # Parses SEC filing tables
├── fetch_sec_details.py                        # Fetches SEC filing details
├── finalize_csv_and_sources.py                 # Finalizes the CSV and sources.md
├── make_notebook.py                            # Rebuilds the notebook
├── build_deck.py                               # Rebuilds the PowerPoint deck
├── semiconductor_supply_chain_dataset.csv      # 19-quarter verified dataset
├── analysis_summary.json                       # All reported metrics
├── qcom_sec_facts.json, qct_sec_raw.json, qct_sec_tables.json, sec_extra_parsed.json
├── sources.md                                  # Quarter-by-quarter source table
├── requirements.txt
├── .gitignore
├── charts/                                     # 5 BI charts (PNG)
├── Qualcomm_SoC_Supply_Chain_Yield_Risk_Eduardo_Santos.pptx
└── Qualcomm_SoC_Supply_Chain_Yield_Risk_Eduardo_Santos.pdf         # Executive presentation (9 slides)
~~~

## Tech Stack

Python, pandas, NumPy, Matplotlib, Jupyter Notebook, Beautiful Soup (SEC filing parsing), python-pptx. Executive presentation in PowerPoint and PDF.

## How to Run

~~~bash
git clone https://github.com/Edatum/semiconductor-supply-chain-risk.git
cd semiconductor-supply-chain-risk
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

python analyze_supply_chain.py   # reruns correlations, permutation tests, Monte Carlo and charts/
jupyter notebook semiconductor_supply_chain_analytics.ipynb
~~~

The analysis scripts locate their inputs relative to their own folder. The SEC extraction scripts re-download public filings and are only needed to rebuild the dataset from scratch.

## Data Source Attribution

QUALCOMM Incorporated and Taiwan Semiconductor Manufacturing Company filings published on SEC EDGAR (https://www.sec.gov/edgar), with TSMC node-share compilations from YX Insights and StockAnalysis as listed in [sources.md](sources.md). Used for educational portfolio purposes.

---

**Eduardo Santos Flores** · EdoAnalytics · [LinkedIn](https://www.linkedin.com/in/biengineer) · [Notion Portfolio](https://app.notion.com/p/43a713db3510814eb1dae7df923ae284)
