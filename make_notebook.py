import os
import nbformat as nbf

nb = nbf.v4.new_notebook()
cells = []

cells.append(nbf.v4.new_markdown_cell(
    "# Semiconductor Supply Chain and Foundry Yield-to-Ship Risk Analytics\n\n"
    "In this notebook I track how TSMC leading-edge node share lines up with Qualcomm QCT revenue, gross margins, and inventory across 19 verified quarters from Q1 2022 through Q3 2026. "
    "Then I run a 10,000-iteration Monte Carlo stress test anchored on Qualcomm FY2026 QCT revenue ($9,302M per quarter) to measure how foundry yield dips and OSAT packaging delays affect order fill rates and quarterly revenue at risk.\n\n"
    "**Author:** Eduardo Santos Flores (EdoAnalytics)  \n"
    "**Data Sources:** SEC EDGAR Form 10-K and 10-Q filings for Qualcomm (CIK 0000804328) and SEC Form 6-K quarterly earnings releases for TSMC (CIK 0001046179)."
))

cells.append(nbf.v4.new_markdown_cell("## Phase 1. Data Radiography and Quality Audit"))

cells.append(nbf.v4.new_code_cell(
    "import json\n"
    "import numpy as np\n"
    "import pandas as pd\n"
    "import matplotlib.pyplot as plt\n"
    "import matplotlib.ticker as mtick\n"
    "from scipy.stats import pearsonr\n\n"
    "# I load the raw SEC-verified dataset without modifying it\n"
    "df = pd.read_csv('semiconductor_supply_chain_dataset.csv')\n"
    "print('Rows and columns:', df.shape)\n"
    "print('Period covered:', df['calendar_quarter'].iloc[0], 'to', df['calendar_quarter'].iloc[-1])\n"
    "print('Total missing values:', int(df.isna().sum().sum()))\n"
    "mix = df['qcom_qct_handsets_musd'] + df['qcom_qct_automotive_musd'] + df['qcom_qct_iot_musd'] + df['qcom_qct_rffe_musd']\n"
    "print('QCT mix recon max gap ($M):', float((df['qcom_qct_rev_musd'] - mix).abs().max()))\n"
    "df[['calendar_quarter', 'qcom_fiscal_quarter', 'qcom_qct_rev_musd', 'qcom_qct_handsets_musd', 'qcom_qct_rffe_musd', 'qcom_qct_automotive_musd', 'qcom_qct_iot_musd', 'qcom_handsets_share_qct_pct', 'qcom_dio_days']].head(6)"
))

cells.append(nbf.v4.new_markdown_cell(
    "**Conclusion.** The panel has 19 consecutive calendar quarters and zero missing values across all 29 columns, including `qcom_qct_rffe_musd`. "
    "I verified that the sum of quarterly QCT revenues matches Qualcomm 10-K annual totals exactly ($38,367M in FY2025 and $37,208M in FY2026). "
    "In FY2022 Qualcomm reported RF Front-End as a separate QCT line: $1,160M in Q1 2022, $1,046M in Q2 2022, and $992M in Q3 2022. "
    "SEC Note [4] says a substantial portion of RFFE is sold for handsets. From Q4 2022, RFFE was folded into Handsets, Automotive, and IoT, so `qcom_qct_rffe_musd` is 0.0 after that point. "
    "With RFFE included, the four QCT lines equal QCT revenue in every quarter. Handset share is still handsets / QCT, so Q1-Q3 2022 shares are not fully comparable with later quarters. "
    "DIO uses a standardized 91.25-day quarter. Calendar Q3 2024 ran 98 days, so actual-days DIO is 140.9 versus the standardized 131.2."
))

cells.append(nbf.v4.new_markdown_cell("## Phase 2. Foundry Concentration, Margin Divergence, and QoQ Differencing"))

cells.append(nbf.v4.new_code_cell(
    "# I define the 1,000-permutation shuffle test before checking any correlations\n"
    "def shuffle_corr(x, y, n_perm=1000, seed=42):\n"
    "    rng = np.random.default_rng(seed)\n"
    "    x = pd.Series(x).astype(float)\n"
    "    y = pd.Series(y).astype(float)\n"
    "    mask = (~x.isna()) & (~y.isna())\n"
    "    xv, yv = np.asarray(x[mask], float), np.asarray(y[mask], float)\n"
    "    r_obs, p_param = pearsonr(xv, yv)\n"
    "    rho_obs = float(pd.Series(xv).rank().corr(pd.Series(yv).rank()))\n"
    "    null_r = np.array([np.corrcoef(xv, rng.permutation(yv))[0, 1] for _ in range(n_perm)])\n"
    "    lo, hi = np.percentile(null_r, [2.5, 97.5])\n"
    "    n_extreme = int((np.abs(null_r) >= abs(r_obs)).sum())\n"
    "    p_perm = (n_extreme + 1) / (n_perm + 1) if n_extreme == 0 else n_extreme / n_perm\n"
    "    p_perm_display = '< 0.001' if n_extreme == 0 or p_perm < 0.001 else f'{p_perm:.3f}'\n"
    "    p_param_display = '< 0.001' if p_param < 0.001 else f'{p_param:.3f}'\n"
    "    verdict = 'Real' if (r_obs < lo or r_obs > hi) else 'Possible chance'\n"
    "    return pd.Series({\n"
    "        'n': len(xv),\n"
    "        'pearson_r': round(float(r_obs), 3),\n"
    "        'p_param': p_param_display,\n"
    "        'spearman_rho': round(rho_obs, 3),\n"
    "        'p_perm': p_perm_display,\n"
    "        'verdict': verdict,\n"
    "    })\n\n"
    "pairs = {\n"
    "    'TSMC <=5nm Share vs Qualcomm GM': ('tsmc_leading_edge_5nm_below_pct', 'qcom_gross_margin_pct'),\n"
    "    'TSMC <=5nm Share vs Margin Spread': ('tsmc_leading_edge_5nm_below_pct', 'gm_spread_tsmc_minus_qcom_pp'),\n"
    "    'TSMC Revenue vs TSMC GM': ('tsmc_rev_busd', 'tsmc_gross_margin_pct'),\n"
    "    'Qualcomm Auto Revenue vs Inventory': ('qcom_qct_automotive_musd', 'qcom_inventory_musd'),\n"
    "    'Qualcomm DIO vs QCT Revenue': ('qcom_dio_days', 'qcom_qct_rev_musd'),\n"
    "}\n"
    "level_table = pd.DataFrame({k: shuffle_corr(df[a], df[b]) for k, (a, b) in pairs.items()}).T\n"
    "diff_table = pd.DataFrame({k: shuffle_corr(df[a].diff(), df[b].diff()) for k, (a, b) in pairs.items()}).T\n"
    "print('Level correlations')\n"
    "display(level_table)\n"
    "print('QoQ first-difference correlations')\n"
    "display(diff_table)"
))

cells.append(nbf.v4.new_markdown_cell(
    "**Conclusion.** In levels, all five pairs pass the 1,000-permutation shuffle test. "
    "TSMC leading-edge share rose from 20% in Q1 2022 to 69% in Q3 2026, while Qualcomm gross margin moved from 58.37% to 50.75% (r = -0.677, permutation p = 0.001). "
    "TSMC gross margin reached 66.41% in Q3 2026 after peaking at 67.72% in Q2 2026, and the margin spread reached +15.66 percentage points. "
    "After QoQ first differencing, only DIO vs. QCT revenue remains a clear signal (r = -0.857, p < 0.001). "
    "The other four pairs, including leading-edge share vs. Qualcomm gross margin, leading-edge share vs. margin spread, and automotive revenue vs. inventory, fall to Possible chance. "
    "The level results can reflect shared trends. They do not show that node concentration caused the margin changes."
))

cells.append(nbf.v4.new_markdown_cell("## Phase 3. Inventory Cycle and Lag Check"))

cells.append(nbf.v4.new_code_cell(
    "# I check whether DIO moves ahead of or behind QCT revenue growth\n"
    "df['qct_qoq_pct'] = df['qcom_qct_rev_musd'].pct_change() * 100\n"
    "lag_df = pd.DataFrame({\n"
    "    'Lag 0 (Same Quarter)': shuffle_corr(df['qcom_dio_days'], df['qct_qoq_pct']),\n"
    "    'Lag 1 (DIO -> Next Qtr QCT QoQ)': shuffle_corr(df['qcom_dio_days'], df['qct_qoq_pct'].shift(-1)),\n"
    "    'Lag 2 (DIO -> +2 Qtr QCT QoQ)': shuffle_corr(df['qcom_dio_days'], df['qct_qoq_pct'].shift(-2)),\n"
    "}).T\n"
    "lag_df"
))

cells.append(nbf.v4.new_markdown_cell(
    "**Conclusion.** Contemporaneous DIO and QCT revenue move against each other in levels (r = -0.758) and more strongly after QoQ differencing (r = -0.857). "
    "None of the quarter-over-quarter lag correlations clear the 95% permutation threshold on 17 to 18 quarters, so DIO works best as a same-quarter stress indicator rather than a standalone forecasting signal. "
    "Automotive revenue rose 5.87x from $339M to $1,989M, and the level correlation with ending inventory is r = 0.773. After differencing that pair is r = 0.323 and rated Possible chance. "
    "Handset revenue also fell from $7,824M in Q4 2025 to $5,138M in Q3 2026, so the 2026 inventory rebuild coincides with both automotive growth and a handset revenue decline. "
    "AEC-Q100 qualification is a plausible operating constraint, but the public series does not isolate that effect from the concurrent handset slowdown. "
    "The 120-day reference band and 135-day trigger are internal analyst benchmarks. 8 of 19 quarters exceed 135 days."
))

cells.append(nbf.v4.new_markdown_cell("## Phase 4. Monte Carlo Yield-to-Ship and Packaging Stress Test (Simulated)"))

cells.append(nbf.v4.new_code_cell(
    "# Explicit simulation anchored on verified FY2026 QCT quarterly average ($9,302M)\n"
    "# Assumptions: baseline yield 0.70, ramp penalty 1.4, leading-edge exposure 0.65,\n"
    "# fungible buffer 10.0 days, revenue-at-risk cap 0.35. Expediting recovery is not applied.\n"
    "def run_mc(seed=42, n_sim=10000, fungible_buffer_days=10.0, lead_exp=0.65, ramp_penalty=1.4):\n"
    "    rng = np.random.default_rng(seed)\n"
    "    qct_base = 37208.0 / 4.0\n"
    "    qtr_days = 91.25\n"
    "    scenarios = {\n"
    "        'Baseline Normal Ops': ((0.0, 0.015), (0.0, 0.5)),\n"
    "        'Foundry Yield Dip (3-8 pp)': ((0.03, 0.08), (0.0, 0.5)),\n"
    "        'OSAT/CoWoS Delay (2-4 wk)': ((0.0, 0.015), (2.0, 4.0)),\n"
    "        'Compound Shock (Yield + Delay)': ((0.03, 0.08), (2.0, 4.0)),\n"
    "    }\n"
    "    rows = []\n"
    "    means = {}\n"
    "    for name, (yr, dr) in scenarios.items():\n"
    "        y_drop = rng.uniform(yr[0], yr[1], n_sim)\n"
    "        d_wk = rng.uniform(dr[0], dr[1], n_sim)\n"
    "        rel_loss = (y_drop / 0.70) * lead_exp * ramp_penalty\n"
    "        shock_days = rel_loss * qtr_days + (d_wk * 7.0) * lead_exp\n"
    "        unbuf = np.maximum(0.0, shock_days - fungible_buffer_days)\n"
    "        loss_frac = np.minimum(0.35, unbuf / qtr_days)\n"
    "        rev_risk = qct_base * loss_frac\n"
    "        fill = (1.0 - loss_frac) * 100.0\n"
    "        means[name] = float(rev_risk.mean())\n"
    "        rows.append({\n"
    "            'Scenario': name,\n"
    "            'Mean Buffer Hit (d)': round(float(shock_days.mean()), 1),\n"
    "            'Mean Fill Rate (%)': round(float(fill.mean()), 2),\n"
    "            'P05 Fill Rate (%)': round(float(np.percentile(fill, 5)), 2),\n"
    "            'Mean Rev at Risk ($M)': round(float(rev_risk.mean()), 1),\n"
    "            'P95 Rev at Risk ($M)': round(float(np.percentile(rev_risk, 95)), 1),\n"
    "        })\n"
    "    yield_mean = round(means['Foundry Yield Dip (3-8 pp)'], 1)\n"
    "    osat_mean = round(means['OSAT/CoWoS Delay (2-4 wk)'], 1)\n"
    "    ratio = None if yield_mean == 0 else round(osat_mean / yield_mean, 1)\n"
    "    return pd.DataFrame(rows), ratio, round(means['Compound Shock (Yield + Delay)'], 1)\n\n"
    "mc_10d, ratio_10d, compound_10d = run_mc(seed=42, fungible_buffer_days=10.0)\n"
    "mc_20d, ratio_20d, compound_20d = run_mc(seed=42, fungible_buffer_days=20.0)\n"
    "print('=== Tight Launch Buffer (10 Fungible Finished-Die Days) ===')\n"
    "display(mc_10d)\n"
    "print('OSAT vs yield mean ratio at 10-day buffer:', ratio_10d)\n"
    "print('=== Sensitivity Check: Expanded Buffer (20 Fungible Days) ===')\n"
    "display(mc_20d)\n\n"
    "sens_rows = []\n"
    "for label, buf, exp, ramp in [\n"
    "    ('buffer_0d', 0.0, 0.65, 1.4),\n"
    "    ('buffer_5d', 5.0, 0.65, 1.4),\n"
    "    ('buffer_10d', 10.0, 0.65, 1.4),\n"
    "    ('buffer_15.75d', 15.75, 0.65, 1.4),\n"
    "    ('buffer_20d', 20.0, 0.65, 1.4),\n"
    "    ('exposure_100pct', 10.0, 1.0, 1.4),\n"
    "    ('ramp_1_0x', 10.0, 0.65, 1.0),\n"
    "]:\n"
    "    table, ratio, compound = run_mc(seed=42, fungible_buffer_days=buf, lead_exp=exp, ramp_penalty=ramp)\n"
    "    yield_mean = float(table.loc[table['Scenario']=='Foundry Yield Dip (3-8 pp)', 'Mean Rev at Risk ($M)'].iloc[0])\n"
    "    osat_mean = float(table.loc[table['Scenario']=='OSAT/CoWoS Delay (2-4 wk)', 'Mean Rev at Risk ($M)'].iloc[0])\n"
    "    sens_rows.append({\n"
    "        'Case': label,\n"
    "        'Buffer days': buf,\n"
    "        'Exposure': exp,\n"
    "        'Ramp penalty': ramp,\n"
    "        'Yield mean ($M)': yield_mean,\n"
    "        'OSAT mean ($M)': osat_mean,\n"
    "        'OSAT/yield': ratio,\n"
    "        'Compound mean ($M)': compound,\n"
    "    })\n"
    "sens = pd.DataFrame(sens_rows)\n"
    "print('=== Sensitivity table ===')\n"
    "display(sens)\n"
    "summary = json.load(open('analysis_summary.json'))\n"
    "print('JSON ratio:', summary['osat_vs_yield_ratio_10d_buffer'])\n"
    "print('JSON compound 10d / 20d:', summary['monte_carlo_main']['Compound Shock (Yield + Delay)']['mean_rev_at_risk_musd'], summary['monte_carlo_high_buffer_20d']['Compound Shock (Yield + Delay)']['mean_rev_at_risk_musd'])"
))

cells.append(nbf.v4.new_markdown_cell(
    "**Conclusion.** Under a tight 10-day fungible finished-die buffer, a standalone 3 to 8 percentage point yield dip stays mostly contained ($7.2M mean, $62.3M P95 risk), because the buffer absorbs 7.7 to 10.6 shock days. "
    "A 2 to 4 week OSAT or CoWoS packaging delay shows $463.3M mean and $889.4M P95 in-quarter revenue at risk, with a 95.02% mean fill rate. That delay may defer revenue across quarters rather than permanently lose it. "
    "When both shocks happen together, mean quarterly revenue at risk reaches $1,042.1M ($1,567.1M at P95) and fill rate drops to 88.80%. "
    "The OSAT-vs-yield mean ratio is 64.3x only under the assumed 10-day buffer. At 0 days the ratio is 1.9x, and at 5 days it is 3.5x. "
    "Raising the fungible buffer from 10 days to 20 days cuts compound mean risk by 86.3% to $142.6M. "
    "These stress-test numbers are simulated under explicit assumptions, because foundry wafer yields and SKU-level finished buffers are proprietary."
))

cells.append(nbf.v4.new_markdown_cell("## Phase 5. Visual Summary"))
cells.append(nbf.v4.new_code_cell(
    "from IPython.display import Image, display\n"
    "for fn in ['chart1_tsmc_node_concentration.png', 'chart2_margin_divergence.png', 'chart3_qcom_inventory_dio_cycle.png', 'chart4_qct_mix_automotive_shift.png', 'chart5_monte_carlo_yield_risk.png']:\n"
    "    display(Image(filename='charts/' + fn, width=720))"
))

nb["cells"] = cells
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
nb_path = os.path.join(BASE_DIR, "semiconductor_supply_chain_analytics.ipynb")
with open(nb_path, "w") as f:
    nbf.write(nb, f)
print("Wrote notebook:", nb_path)
