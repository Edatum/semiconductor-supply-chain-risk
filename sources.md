# Verified Data Sources

Every quarterly figure in `semiconductor_supply_chain_dataset.csv` (19 consecutive calendar quarters from Q1 2022 through Q3 2026) comes from official public SEC filings and earnings releases.

## Primary Sources
- **Qualcomm Consolidated Financials (Revenue, Cost of Revenue, Gross Margin, Inventory, DIO):** SEC EDGAR XBRL Company Facts for QUALCOMM Incorporated (CIK 0000804328), `https://data.sec.gov/api/xbrl/companyfacts/CIK0000804328.json`.
- **Qualcomm QCT Segment Breakdown (Handsets, RFFE, Automotive, IoT):** SEC EDGAR Form 10-Q and Form 10-K `Composition of Certain Financial Statement Items - Revenues (Details)` tables.
- **TSMC Quarterly Wafer Revenue & Process-Node Share (Q1 2022 - Q4 2023):** Official TSMC SEC Form 6-K quarterly earnings releases (CIK 0001046179).
- **TSMC Quarterly Wafer Revenue, Process-Node Share & Gross Margin (Q1 2024 - Q3 2026):** YX Insights compilation of TSMC SEC Form 6-K quarterly releases (`https://www.yxinsights.com/p/tsmc-revenue-by-node`) and StockAnalysis TSMC quarterly financials (`https://stockanalysis.com/stocks/tsm/financials/?p=quarterly`).
- **Global Semiconductor Industry Cycle Context (SIA / WSTS):** Semiconductor Industry Association / WSTS global sales tracker (`https://www.sincevision.com/news/industry-insights/110` and `https://www.semiconductors.org/`). Global sales reached $627.6B in 2024 (+19.1%), $791.7B in 2025 (+25.6%), and $298.5B (Q1 2026), $403.3B (Q2 2026), $517.7B (Q3 2026).

## FY2022 RFFE Reporting Change
In FY2022 Qualcomm reported QCT RF Front-End (RFFE) as a separate revenue line. SEC Note [4] on the FY2022 10-Q revenue tables states: "Includes all revenues from sales of 4G, 5G sub-6 and 5G millimeter wave RFFE products (a substantial portion of which are sold for use in mobile handsets) and excludes radio frequency transceiver components."

Calendar Q1-Q3 2022 RFFE values from those SEC tables are:
- Q1 2022 (FY22 Q2): USD 1,160M. Source: https://www.sec.gov/Archives/edgar/data/804328/000172894922000026/R25.htm
- Q2 2022 (FY22 Q3): USD 1,046M. Source: https://www.sec.gov/Archives/edgar/data/804328/000172894922000040/R26.htm
- Q3 2022 (FY22 Q4): USD 992M, equal to FY22 annual RFFE of USD 4,330M minus the first three fiscal quarters. Source: https://www.sec.gov/Archives/edgar/data/804328/000080432822000021/R45.htm

From Q4 2022 (FY23 Q1) onward, Qualcomm folded RFFE into Handsets, Automotive, and IoT. `qcom_qct_rffe_musd` is 0.0 in those quarters. With RFFE included, Handsets + Automotive + IoT + RFFE equals `qcom_qct_rev_musd` in every quarter.

`qcom_handsets_share_qct_pct` remains handsets / QCT. In Q1-Q3 2022 that share excludes separately reported RFFE from the numerator, so it is not fully comparable with later quarters. Because Note [4] says a substantial portion of RFFE is sold for handsets, the FY2022 handset share understates the handset-related mix relative to the post-fold-in definition.

## Data Dictionary
| Column | Definition | Unit / notes |
| --- | --- | --- |
| calendar_quarter | Calendar quarter label | Q1 2022 through Q3 2026 |
| period_end_ym | Period-end year-month key | YYYY-MM |
| qcom_fiscal_quarter | Qualcomm fiscal quarter aligned to the calendar quarter | Example: Q1 2022 = FY22 Q2 |
| qcom_period_end_date | Qualcomm fiscal period-end date | YYYY-MM-DD |
| qcom_total_rev_musd | Qualcomm total revenue | USD millions |
| qcom_cogs_musd | Qualcomm cost of revenue | USD millions |
| qcom_gross_margin_pct | Qualcomm gross margin | Percent |
| qcom_inventory_musd | Qualcomm ending inventory | USD millions |
| qcom_dio_days | Days inventory outstanding | `(inventory / quarterly COGS) x 91.25` |
| qcom_qct_rev_musd | QCT segment revenue | USD millions |
| qcom_qct_handsets_musd | QCT handset revenue | USD millions. FY2022 excludes separately reported RFFE |
| qcom_qct_automotive_musd | QCT automotive revenue | USD millions |
| qcom_qct_iot_musd | QCT IoT revenue | USD millions |
| qcom_qct_rffe_musd | QCT RFFE revenue reported as its own line | USD millions. 1160.0, 1046.0, 992.0 in Q1-Q3 2022; 0.0 from Q4 2022 |
| qcom_qct_share_pct | QCT revenue / Qualcomm total revenue | Percent |
| qcom_handsets_share_qct_pct | Handset revenue / QCT revenue | Percent. See FY2022 RFFE footnote |
| qcom_auto_share_qct_pct | Automotive revenue / QCT revenue | Percent |
| tsmc_rev_busd | TSMC quarterly revenue | USD billions |
| tsmc_gross_margin_pct | TSMC gross margin | Percent |
| tsmc_2nm_pct | TSMC 2nm share of wafer revenue | Percent |
| tsmc_3nm_pct | TSMC 3nm share of wafer revenue | Percent |
| tsmc_5nm_pct | TSMC 5nm/4nm share of wafer revenue | Percent |
| tsmc_7nm_pct | TSMC 7nm share of wafer revenue | Percent |
| tsmc_leading_edge_5nm_below_pct | 2nm + 3nm + 5nm/4nm share | Percent |
| tsmc_advanced_7nm_below_pct | Advanced node share, 7nm and below | Percent |
| tsmc_mature_above_7nm_pct | Mature node share, above 7nm | Percent |
| gm_spread_tsmc_minus_qcom_pp | TSMC gross margin minus Qualcomm gross margin | Percentage points |
| qcom_sec_url | Qualcomm SEC revenue-detail table URL | URL |
| tsmc_source_url | TSMC source URL for that quarter | URL |

## Decision Log
- Keep the 19-quarter SEC panel as the only observation set. Do not interpolate missing quarters.
- Standardize DIO on 91.25 days so quarters are comparable. Document the 98-day Q3 2024 quarter separately: actual-days DIO is 140.9 versus standardized 131.2.
- Treat the 120-day DIO reference band and 135-day trigger as internal analyst benchmarks. 8 of 19 quarters exceed 135 days.
- Add `qcom_qct_rffe_musd` so Q1-Q3 2022 QCT mix reconciles to reported QCT revenue. Use 0.0 after the FY2023 fold-in rather than leaving the field blank.
- Report both level correlations and QoQ first-difference correlations. After differencing, only DIO vs. QCT revenue remains a clear signal (r = -0.857).
- Keep Monte Carlo outputs as scenario stress tests. Document 0.70, 1.4, 65%, 10.0 days, and the 35% cap as analyst assumptions. Do not apply the unused 25% expediting recovery.
- Present the 64.3x OSAT-vs-yield mean ratio only with the 10-day fungible buffer. Publish the buffer, exposure, and ramp sensitivity table beside that headline.
- Describe a 2-4 week OSAT delay as in-quarter revenue at risk that may be deferred across quarters, not as a permanent revenue loss.
- Keep lag tests that fail the permutation screen out of the findings.

## Quarter-by-Quarter Source Table
| Calendar Quarter | Qualcomm Fiscal Quarter | Qualcomm SEC Filing URL | TSMC Source URL |
| --- | --- | --- | --- |
| Q1 2022 | FY22 Q2 | https://www.sec.gov/Archives/edgar/data/804328/000172894922000026/R25.htm | https://www.sec.gov/Archives/edgar/data/1046179/000156459022014381/tsm-ex991_6.htm |
| Q2 2022 | FY22 Q3 | https://www.sec.gov/Archives/edgar/data/804328/000172894922000040/R26.htm | https://www.sec.gov/Archives/edgar/data/1046179/000156459022025726/tsm-ex991_6.htm |
| Q3 2022 | FY22 Q4 | https://www.sec.gov/Archives/edgar/data/804328/000080432822000021/R45.htm | https://www.sec.gov/Archives/edgar/data/1046179/000156459022034145/tsm-ex991_104.htm |
| Q4 2022 | FY23 Q1 | https://www.sec.gov/Archives/edgar/data/804328/000080432823000006/R26.htm | https://www.sec.gov/Archives/edgar/data/1046179/000156459023000363/tsm-ex991_38.htm |
| Q1 2023 | FY23 Q2 | https://www.sec.gov/Archives/edgar/data/804328/000080432823000023/R23.htm | https://www.sec.gov/Archives/edgar/data/1046179/000162828023012121/a1q23e_withguidancexfinal.htm |
| Q2 2023 | FY23 Q3 | https://www.sec.gov/Archives/edgar/data/804328/000080432823000043/R23.htm | https://www.sec.gov/Archives/edgar/data/1046179/000162828023025146/a2q23e_withguidancexfinalx.htm |
| Q3 2023 | FY23 Q4 | https://www.sec.gov/Archives/edgar/data/804328/000080432823000055/R44.htm | https://www.sec.gov/Archives/edgar/data/1046179/000104617923000014/a3q23e_withguidancexfinal.htm |
| Q4 2023 | FY24 Q1 | https://www.sec.gov/Archives/edgar/data/804328/000080432824000017/R22.htm | https://www.sec.gov/Archives/edgar/data/1046179/000104617924000005/a4q24e_withguidancexfinal.htm |
| Q1 2024 | FY24 Q2 | https://www.sec.gov/Archives/edgar/data/804328/000080432824000039/R23.htm | https://www.yxinsights.com/p/tsmc-revenue-by-node |
| Q2 2024 | FY24 Q3 | https://www.sec.gov/Archives/edgar/data/804328/000080432824000056/R24.htm | https://www.yxinsights.com/p/tsmc-revenue-by-node |
| Q3 2024 | FY24 Q4 | https://www.sec.gov/Archives/edgar/data/804328/000080432824000075/R42.htm | https://www.yxinsights.com/p/tsmc-revenue-by-node |
| Q4 2024 | FY25 Q1 | https://www.sec.gov/Archives/edgar/data/804328/000080432825000011/R22.htm | https://www.yxinsights.com/p/tsmc-revenue-by-node |
| Q1 2025 | FY25 Q2 | https://www.sec.gov/Archives/edgar/data/804328/000080432825000031/R23.htm | https://www.yxinsights.com/p/tsmc-revenue-by-node |
| Q2 2025 | FY25 Q3 | https://www.sec.gov/Archives/edgar/data/804328/000080432825000045/R27.htm | https://www.yxinsights.com/p/tsmc-revenue-by-node |
| Q3 2025 | FY25 Q4 | https://www.sec.gov/Archives/edgar/data/804328/000080432825000085/R43.htm | https://www.yxinsights.com/p/tsmc-revenue-by-node |
| Q4 2025 | FY26 Q1 | https://www.sec.gov/Archives/edgar/data/804328/000080432826000017/R26.htm | https://www.yxinsights.com/p/tsmc-revenue-by-node |
| Q1 2026 | FY26 Q2 | https://www.sec.gov/Archives/edgar/data/804328/000080432826000061/R27.htm | https://www.yxinsights.com/p/tsmc-revenue-by-node |
| Q2 2026 | FY26 Q3 | https://www.sec.gov/Archives/edgar/data/804328/000080432826000086/R27.htm | https://www.yxinsights.com/p/tsmc-revenue-by-node |
| Q3 2026 | FY26 Q4 | https://www.sec.gov/Archives/edgar/data/804328/000080432826000128/R44.htm | https://www.yxinsights.com/p/tsmc-revenue-by-node |
