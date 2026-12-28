import json, os
from datetime import datetime

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
from scipy.stats import pearsonr

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
base_dir = BASE_DIR
charts_dir = os.path.join(base_dir, "charts")
os.makedirs(charts_dir, exist_ok=True)

# Load the verified 19-quarter SEC dataset without modifying the raw file
df = pd.read_csv(os.path.join(base_dir, "semiconductor_supply_chain_dataset.csv"))
n_q = len(df)
n_columns = int(df.shape[1])

# Blue-only BI Contraste Gris palette matching Eduardo visual library
NAVY = "#0F2944"
BLUE = "#0078D4"
MID_BLUE = "#005A9E"
CYAN = "#3BBBD0"
PALE_BLUE = "#93C5FD"
SLATE = "#64748B"
LIGHT_GRAY = "#CBD5E1"
GRID_GRAY = "#E2E8F0"
TEXT_DARK = "#1E293B"

plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["Liberation Sans", "DejaVu Sans"],
    "axes.edgecolor": LIGHT_GRAY,
    "axes.linewidth": 0.8,
    "axes.grid": True,
    "grid.color": GRID_GRAY,
    "grid.linestyle": "--",
    "grid.linewidth": 0.6,
    "axes.axisbelow": True,
    "figure.facecolor": "#FFFFFF",
    "axes.facecolor": "#FFFFFF",
})

N_PERM = 1000
PERM_SEED = 42


def format_p_display(p):
    """Format p-values so zeros never appear as p = 0.000."""
    p = float(p)
    if p < 0.001:
        return "< 0.001"
    return f"{p:.3f}"


def perm_corr_test(x, y, n_perm=N_PERM, seed=PERM_SEED):
    rng = np.random.default_rng(seed)
    x = pd.Series(x).astype(float)
    y = pd.Series(y).astype(float)
    mask = (~x.isna()) & (~y.isna())
    xv, yv = np.asarray(x[mask], dtype=float), np.asarray(y[mask], dtype=float)
    r_obs, p_param = pearsonr(xv, yv)
    r_obs = float(r_obs)
    p_param = float(p_param)
    rho_obs = float(pd.Series(xv).rank().corr(pd.Series(yv).rank()))
    null_r = np.empty(n_perm)
    for i in range(n_perm):
        null_r[i] = np.corrcoef(xv, rng.permutation(yv))[0, 1]
    lo, hi = np.percentile(null_r, [2.5, 97.5])
    n_extreme = int((np.abs(null_r) >= abs(r_obs)).sum())
    # Store 1/(n_perm+1) when no permutation exceeds |r|, so JSON never stores 0.0
    p_perm = float((n_extreme + 1) / (n_perm + 1)) if n_extreme == 0 else float(n_extreme / n_perm)
    p_perm_raw_zero = n_extreme == 0
    verdict = "Real" if (r_obs < lo or r_obs > hi) else "Possible chance"
    return {
        "n": int(len(xv)),
        "pearson_r": round(r_obs, 3),
        "p_param": round(p_param, 6),
        "p_param_display": format_p_display(p_param),
        "spearman_rho": round(rho_obs, 3),
        "p_perm_1000": round(p_perm, 6),
        "p_perm_display": "< 0.001" if p_perm_raw_zero or p_perm < 0.001 else f"{p_perm:.3f}",
        "null_95_ci": [round(float(lo), 3), round(float(hi), 3)],
        "verdict": verdict,
    }


# Stage 1: Data Radiography & Quality Audit
missing_total = int(df.isna().sum().sum())
df["qcom_rev_qoq_pct"] = df["qcom_total_rev_musd"].pct_change() * 100
df["qct_rev_qoq_pct"] = df["qcom_qct_rev_musd"].pct_change() * 100
df["dio_change_d"] = df["qcom_dio_days"].diff()
df["tsmc_rev_yoy_pct"] = df["tsmc_rev_busd"].pct_change(4) * 100
df["qct_rev_yoy_pct"] = df["qcom_qct_rev_musd"].pct_change(4) * 100

qct_component_sum = (
    df["qcom_qct_handsets_musd"]
    + df["qcom_qct_automotive_musd"]
    + df["qcom_qct_iot_musd"]
    + df["qcom_qct_rffe_musd"]
)
qct_mix_gap = (df["qcom_qct_rev_musd"] - qct_component_sum).round(1)
if not np.allclose(qct_mix_gap, 0.0):
    raise SystemExit(f"QCT mix does not reconcile: {qct_mix_gap.tolist()}")

# Stage 2: Level correlations + QoQ first-difference correlations
corr_pairs = {
    "tsmc_leading_edge_vs_qcom_gm": ("tsmc_leading_edge_5nm_below_pct", "qcom_gross_margin_pct"),
    "tsmc_leading_edge_vs_gm_spread": ("tsmc_leading_edge_5nm_below_pct", "gm_spread_tsmc_minus_qcom_pp"),
    "tsmc_rev_vs_tsmc_gm": ("tsmc_rev_busd", "tsmc_gross_margin_pct"),
    "qcom_auto_vs_inventory": ("qcom_qct_automotive_musd", "qcom_inventory_musd"),
    "qcom_dio_vs_qct_rev": ("qcom_dio_days", "qcom_qct_rev_musd"),
}
correlations = {}
correlations_qoq_diff = {}
for key, (xcol, ycol) in corr_pairs.items():
    correlations[key] = perm_corr_test(df[xcol], df[ycol])
    correlations_qoq_diff[key] = perm_corr_test(df[xcol].diff(), df[ycol].diff())

# Lag analysis: DIO vs next-quarter QCT revenue growth and current QCT revenue
lag_results = {}
for lag in [0, 1, 2]:
    if lag == 0:
        lag_results["lag_0_dio_vs_qct_qoq"] = perm_corr_test(df["qcom_dio_days"], df["qct_rev_qoq_pct"])
    else:
        lag_results[f"lag_{lag}_dio_vs_future_qct_qoq"] = perm_corr_test(
            df["qcom_dio_days"], df["qct_rev_qoq_pct"].shift(-lag)
        )
        lag_results[f"lag_{lag}_qct_qoq_vs_future_dio_chg"] = perm_corr_test(
            df["qct_rev_qoq_pct"], df["dio_change_d"].shift(-lag)
        )

# DIO methodology notes
# Standardized DIO uses 91.25 days. Qualcomm FY24 Q4 (calendar Q3 2024) ran 98 days
# from 2024-06-23 to 2024-09-29, so actual-days DIO is higher than the standardized series.
q3_2024 = df.loc[df["calendar_quarter"] == "Q3 2024"].iloc[0]
q2_2024 = df.loc[df["calendar_quarter"] == "Q2 2024"].iloc[0]
q3_2024_days = (
    datetime.strptime(q3_2024["qcom_period_end_date"], "%Y-%m-%d")
    - datetime.strptime(q2_2024["qcom_period_end_date"], "%Y-%m-%d")
).days
q3_2024_dio_actual = round(float(q3_2024["qcom_inventory_musd"] / q3_2024["qcom_cogs_musd"] * q3_2024_days), 1)
dio_above_135 = df.loc[df["qcom_dio_days"] > 135, "calendar_quarter"].tolist()

# Stage 3: Monte Carlo Yield-to-Ship & Packaging Lead-Time Stress-Test
# Anchored on verified FY2026 Qualcomm QCT quarterly baseline ($37,208M / 4 = $9,302M/qtr).
#
# Scenario parameters (analyst assumptions, not observed disruption records):
# - 0.70 baseline yield: assumed starting yield on a new 3nm/2nm node. A 3-8 pp dip is
#   converted to relative good-die loss as y_drop / 0.70. Foundry yields are confidential.
# - 1.4 ramp penalty: extra replacement-cycle factor because lost leading-edge wafers take
#   about 12 weeks to re-fab. The model uses 1.4, not 1.5.
# - 0.65 leading-edge exposure: assumed share of quarterly QCT revenue tied to <=5nm
#   flagship and automotive nodes.
# - 10.0 fungible buffer days: assumed finished-die days that can ship against a sudden
#   flagship shock. WIP and allocated automotive stock are treated as not immediately
#   fungible. This is not a 45-day finished-goods buffer and not a 15.75-day figure.
# - 0.35 revenue-at-risk cap: maximum quarterly QCT revenue fraction treated as exposed
#   in one shock quarter.
# The 25% expediting/re-binning recovery mentioned in earlier comments is not applied.
MC_BASELINE_YIELD = 0.70
MC_RAMP_PENALTY = 1.4
MC_LEADING_EDGE_EXPOSURE = 0.65
MC_FUNGIBLE_BUFFER_DAYS = 10.0
MC_REV_CAP = 0.35
MC_QTR_DAYS = 91.25
MC_QCT_BASE_MUSD = 37208.0 / 4.0


def run_monte_carlo(
    seed=42,
    n_sim=10000,
    fungible_buffer_days=MC_FUNGIBLE_BUFFER_DAYS,
    leading_edge_exposure=MC_LEADING_EDGE_EXPOSURE,
    ramp_penalty=MC_RAMP_PENALTY,
    baseline_yield=MC_BASELINE_YIELD,
    rev_cap=MC_REV_CAP,
):
    rng = np.random.default_rng(seed)
    qct_base_musd = MC_QCT_BASE_MUSD
    qtr_days = MC_QTR_DAYS
    scenarios = {
        "Baseline Normal Ops": {"yield_drop": (0.00, 0.015), "pkg_delay_wk": (0.0, 0.5)},
        "Foundry Yield Dip (3-8 pp)": {"yield_drop": (0.03, 0.08), "pkg_delay_wk": (0.0, 0.5)},
        "OSAT/CoWoS Delay (2-4 wk)": {"yield_drop": (0.00, 0.015), "pkg_delay_wk": (2.0, 4.0)},
        "Compound Shock (Yield + Delay)": {"yield_drop": (0.03, 0.08), "pkg_delay_wk": (2.0, 4.0)},
    }
    out = {}
    for name, p in scenarios.items():
        y_drop = rng.uniform(p["yield_drop"][0], p["yield_drop"][1], n_sim)
        delay_wk = rng.uniform(p["pkg_delay_wk"][0], p["pkg_delay_wk"][1], n_sim)
        # Relative good-die loss on the assumed leading-edge share, with ramp penalty
        rel_die_loss = (y_drop / baseline_yield) * leading_edge_exposure * ramp_penalty
        delay_days = delay_wk * 7.0
        yield_equiv_days = rel_die_loss * qtr_days
        delay_equiv_days = delay_days * leading_edge_exposure
        total_shock_days = yield_equiv_days + delay_equiv_days
        # Only the fungible finished-die buffer absorbs a sudden shock
        unbuffered_days = np.maximum(0.0, total_shock_days - fungible_buffer_days)
        rev_loss_frac = np.minimum(rev_cap, unbuffered_days / qtr_days)
        rev_at_risk = qct_base_musd * rev_loss_frac
        fill_rate = (1.0 - rev_loss_frac) * 100.0
        out[name] = {
            "mean_rev_at_risk_musd": round(float(rev_at_risk.mean()), 1),
            "p95_rev_at_risk_musd": round(float(np.percentile(rev_at_risk, 95)), 1),
            "mean_fill_rate_pct": round(float(fill_rate.mean()), 2),
            "p05_fill_rate_pct": round(float(np.percentile(fill_rate, 5)), 2),
            "mean_buffer_days_hit": round(float(total_shock_days.mean()), 1),
            "p95_buffer_days_hit": round(float(np.percentile(total_shock_days, 95)), 1),
        }
    return out


def osat_vs_yield_ratio(mc_out):
    yield_mean = mc_out["Foundry Yield Dip (3-8 pp)"]["mean_rev_at_risk_musd"]
    osat_mean = mc_out["OSAT/CoWoS Delay (2-4 wk)"]["mean_rev_at_risk_musd"]
    if yield_mean == 0:
        return None
    return round(float(osat_mean / yield_mean), 1)


def sensitivity_row(label, buffer_days, exposure, ramp_penalty):
    mc_out = run_monte_carlo(
        seed=42,
        n_sim=10000,
        fungible_buffer_days=buffer_days,
        leading_edge_exposure=exposure,
        ramp_penalty=ramp_penalty,
    )
    return {
        "case": label,
        "fungible_buffer_days": buffer_days,
        "leading_edge_exposure": exposure,
        "ramp_penalty": ramp_penalty,
        "yield_dip_mean_musd": mc_out["Foundry Yield Dip (3-8 pp)"]["mean_rev_at_risk_musd"],
        "osat_delay_mean_musd": mc_out["OSAT/CoWoS Delay (2-4 wk)"]["mean_rev_at_risk_musd"],
        "osat_vs_yield_ratio": osat_vs_yield_ratio(mc_out),
        "compound_mean_musd": mc_out["Compound Shock (Yield + Delay)"]["mean_rev_at_risk_musd"],
        "compound_p95_musd": mc_out["Compound Shock (Yield + Delay)"]["p95_rev_at_risk_musd"],
    }


mc_main = run_monte_carlo(seed=42, n_sim=10000, fungible_buffer_days=10.0)
mc_seed_check = run_monte_carlo(seed=99, n_sim=10000, fungible_buffer_days=10.0)
mc_high_buffer = run_monte_carlo(seed=42, n_sim=10000, fungible_buffer_days=20.0)
osat_yield_ratio_10d = osat_vs_yield_ratio(mc_main)
compound_buffer_cut_pct = round(
    (1.0 - mc_high_buffer["Compound Shock (Yield + Delay)"]["mean_rev_at_risk_musd"]
     / mc_main["Compound Shock (Yield + Delay)"]["mean_rev_at_risk_musd"]) * 100.0,
    1,
)

sensitivity_rows = []
for buf in [0.0, 5.0, 10.0, 15.75, 20.0]:
    sensitivity_rows.append(sensitivity_row(f"buffer_{buf:g}d", buf, 0.65, 1.4))
sensitivity_rows.append(sensitivity_row("exposure_100pct", 10.0, 1.0, 1.4))
sensitivity_rows.append(sensitivity_row("ramp_1_0x", 10.0, 0.65, 1.0))

q2_2026 = df.loc[df["calendar_quarter"] == "Q2 2026"].iloc[0]
q3_2026 = df.loc[df["calendar_quarter"] == "Q3 2026"].iloc[0]
q4_2025 = df.loc[df["calendar_quarter"] == "Q4 2025"].iloc[0]

summary = {
    "n_quarters": n_q,
    "n_columns": n_columns,
    "period_start": df["calendar_quarter"].iloc[0],
    "period_end": df["calendar_quarter"].iloc[-1],
    "missing_values": missing_total,
    "fy26_qct_avg_musd": round(MC_QCT_BASE_MUSD, 1),
    "qcom_inv_min_musd": float(df["qcom_inventory_musd"].min()),
    "qcom_inv_max_musd": float(df["qcom_inventory_musd"].max()),
    "qcom_inv_q2_2026_musd": float(q2_2026["qcom_inventory_musd"]),
    "qcom_inv_q3_2026_musd": float(q3_2026["qcom_inventory_musd"]),
    "qcom_dio_min": float(df["qcom_dio_days"].min()),
    "qcom_dio_max": float(df["qcom_dio_days"].max()),
    "qcom_dio_latest": float(df["qcom_dio_days"].iloc[-1]),
    "qcom_dio_q2_2023": float(df.loc[df["calendar_quarter"] == "Q2 2023", "qcom_dio_days"].iloc[0]),
    "qcom_dio_q2_2026": float(q2_2026["qcom_dio_days"]),
    "qcom_dio_q4_2025": float(df.loc[df["calendar_quarter"] == "Q4 2025", "qcom_dio_days"].iloc[0]),
    "qcom_gm_start": float(df["qcom_gross_margin_pct"].iloc[0]),
    "qcom_gm_latest": float(df["qcom_gross_margin_pct"].iloc[-1]),
    "tsmc_gm_min": float(df["tsmc_gross_margin_pct"].min()),
    "tsmc_gm_max": float(df["tsmc_gross_margin_pct"].max()),
    "tsmc_gm_latest": float(df["tsmc_gross_margin_pct"].iloc[-1]),
    "gm_spread_start": float(df["gm_spread_tsmc_minus_qcom_pp"].iloc[0]),
    "gm_spread_latest": float(df["gm_spread_tsmc_minus_qcom_pp"].iloc[-1]),
    "tsmc_adv_start": int(df["tsmc_advanced_7nm_below_pct"].iloc[0]),
    "tsmc_adv_latest": int(df["tsmc_advanced_7nm_below_pct"].iloc[-1]),
    "tsmc_lead_start": int(df["tsmc_leading_edge_5nm_below_pct"].iloc[0]),
    "tsmc_lead_latest": int(df["tsmc_leading_edge_5nm_below_pct"].iloc[-1]),
    "tsmc_rev_start_busd": float(df["tsmc_rev_busd"].iloc[0]),
    "tsmc_rev_latest_busd": float(df["tsmc_rev_busd"].iloc[-1]),
    "tsmc_3nm_first_pct": int(df.loc[df["calendar_quarter"] == "Q3 2023", "tsmc_3nm_pct"].iloc[0]),
    "tsmc_3nm_latest_pct": int(df["tsmc_3nm_pct"].iloc[-1]),
    "tsmc_5nm_latest_pct": int(df["tsmc_5nm_pct"].iloc[-1]),
    "tsmc_2nm_q2_2026_pct": int(df.loc[df["calendar_quarter"] == "Q2 2026", "tsmc_2nm_pct"].iloc[0]),
    "tsmc_2nm_latest_pct": int(df["tsmc_2nm_pct"].iloc[-1]),
    "tsmc_mature_start": int(df["tsmc_mature_above_7nm_pct"].iloc[0]),
    "tsmc_mature_latest": int(df["tsmc_mature_above_7nm_pct"].iloc[-1]),
    "qcom_auto_start_musd": float(df["qcom_qct_automotive_musd"].iloc[0]),
    "qcom_auto_latest_musd": float(df["qcom_qct_automotive_musd"].iloc[-1]),
    "qcom_auto_growth_x": round(float(df["qcom_qct_automotive_musd"].iloc[-1] / df["qcom_qct_automotive_musd"].iloc[0]), 2),
    "qcom_auto_share_latest_pct": float(df["qcom_auto_share_qct_pct"].iloc[-1]),
    "qcom_handsets_q4_2025_musd": float(q4_2025["qcom_qct_handsets_musd"]),
    "qcom_handsets_latest_musd": float(df["qcom_qct_handsets_musd"].iloc[-1]),
    "qcom_handsets_share_latest_pct": float(df["qcom_handsets_share_qct_pct"].iloc[-1]),
    "qcom_handsets_share_q1_2022_pct": float(df["qcom_handsets_share_qct_pct"].iloc[0]),
    "qcom_iot_latest_musd": float(df["qcom_qct_iot_musd"].iloc[-1]),
    "qcom_iot_share_latest_pct": round(float(df["qcom_qct_iot_musd"].iloc[-1] / df["qcom_qct_rev_musd"].iloc[-1] * 100.0), 1),
    "qcom_qct_latest_musd": float(df["qcom_qct_rev_musd"].iloc[-1]),
    "qcom_qct_q4_2025_musd": float(q4_2025["qcom_qct_rev_musd"]),
    "qcom_inv_q1_2022_musd": float(df["qcom_inventory_musd"].iloc[0]),
    "qcom_inv_q4_2022_musd": float(df.loc[df["calendar_quarter"] == "Q4 2022", "qcom_inventory_musd"].iloc[0]),
    "qct_rffe_q1_2022_musd": float(df.loc[df["calendar_quarter"] == "Q1 2022", "qcom_qct_rffe_musd"].iloc[0]),
    "qct_rffe_q2_2022_musd": float(df.loc[df["calendar_quarter"] == "Q2 2022", "qcom_qct_rffe_musd"].iloc[0]),
    "qct_rffe_q3_2022_musd": float(df.loc[df["calendar_quarter"] == "Q3 2022", "qcom_qct_rffe_musd"].iloc[0]),
    "qct_mix_reconciles": True,
    "handsets_share_footnote": (
        "qcom_handsets_share_qct_pct = handsets / QCT. In Q1-Q3 2022, QCT also includes "
        "separately reported RFFE, so handset share is not fully comparable with later quarters "
        "after RFFE was folded into Handsets, Automotive, and IoT. SEC Note [4] states that a "
        "substantial portion of RFFE is sold for handsets."
    ),
    "dio_methodology": {
        "formula": "(Ending Inventory / Quarterly COGS) x 91.25",
        "standardized_quarter_days": 91.25,
        "q3_2024_quarter_days": int(q3_2024_days),
        "q3_2024_dio_standardized": float(q3_2024["qcom_dio_days"]),
        "q3_2024_dio_actual_days": q3_2024_dio_actual,
        "reference_band_days": 120,
        "trigger_days": 135,
        "quarters_above_135": int(len(dio_above_135)),
        "quarters_above_135_list": dio_above_135,
        "benchmark_note": (
            "The 120-day reference band and 135-day trigger are internal analyst benchmarks "
            "for this portfolio, not Qualcomm-reported targets."
        ),
    },
    "correlations": correlations,
    "correlations_qoq_diff": correlations_qoq_diff,
    "lags": lag_results,
    "monte_carlo_parameters": {
        "baseline_yield": MC_BASELINE_YIELD,
        "baseline_yield_rationale": "Assumed starting yield on a new 3nm/2nm node. Foundry yields are confidential.",
        "ramp_penalty": MC_RAMP_PENALTY,
        "ramp_penalty_rationale": "Replacement-cycle factor for lost leading-edge wafers that take about 12 weeks to re-fab. The model uses 1.4.",
        "leading_edge_exposure": MC_LEADING_EDGE_EXPOSURE,
        "leading_edge_exposure_rationale": "Assumed share of quarterly QCT revenue tied to <=5nm flagship and automotive nodes.",
        "fungible_buffer_days": MC_FUNGIBLE_BUFFER_DAYS,
        "fungible_buffer_rationale": "Assumed finished-die days that can ship against a sudden flagship shock. WIP cannot ship immediately.",
        "rev_at_risk_cap": MC_REV_CAP,
        "rev_at_risk_cap_rationale": "Maximum quarterly QCT revenue fraction treated as exposed in one shock quarter.",
        "expediting_recovery_applied": False,
        "osat_delay_note": (
            "A 2-4 week OSAT packaging delay can defer QCT revenue across quarters rather than permanently lose it. "
            "The Monte Carlo figures are in-quarter revenue at risk under the stated buffer assumption."
        ),
    },
    "monte_carlo_main": mc_main,
    "monte_carlo_seed99_check": mc_seed_check,
    "monte_carlo_high_buffer_20d": mc_high_buffer,
    "osat_vs_yield_ratio_10d_buffer": osat_yield_ratio_10d,
    "compound_buffer_cut_10d_to_20d_pct": compound_buffer_cut_pct,
    "monte_carlo_sensitivity": {
        "note": (
            "OSAT-vs-yield ratio and compound mean risk are conditional on the assumed fungible buffer, "
            "leading-edge exposure, and ramp penalty. The 64.3x headline uses the 10-day, 65%, 1.4x baseline."
        ),
        "rows": sensitivity_rows,
    },
}

with open(os.path.join(base_dir, "analysis_summary.json"), "w") as f:
    json.dump(summary, f, indent=2)

print("=== KEY VERIFIED STATS ===")
print(json.dumps(summary, indent=2))

# ======================== CHARTS (300 DPI, BLUE-ONLY BI) ========================
x = np.arange(n_q)
q_labels = [q.replace(" 20", "\n'") for q in df["calendar_quarter"]]
tick_idx = list(range(0, n_q, 2)) + ([n_q - 1] if (n_q - 1) % 2 != 0 else [])

# CHART 1: TSMC Wafer Revenue Mix by Process Node + Total Revenue
fig, ax1 = plt.subplots(figsize=(8.6, 4.4), dpi=300)
ax1.bar(x, df["tsmc_2nm_pct"], label="2nm (2026 ramp)", color="#07192B", width=0.72)
b2 = df["tsmc_2nm_pct"].values
ax1.bar(x, df["tsmc_3nm_pct"], bottom=b2, label="3nm", color=NAVY, width=0.72)
b3 = b2 + df["tsmc_3nm_pct"].values
ax1.bar(x, df["tsmc_5nm_pct"], bottom=b3, label="5nm / 4nm", color=BLUE, width=0.72)
b5 = b3 + df["tsmc_5nm_pct"].values
ax1.bar(x, df["tsmc_7nm_pct"], bottom=b5, label="7nm", color=CYAN, width=0.72)
b7 = b5 + df["tsmc_7nm_pct"].values
ax1.bar(x, df["tsmc_mature_above_7nm_pct"], bottom=b7, label="Mature (>7nm)", color="#CBD5E1", width=0.72)
ax1.set_ylim(0, 108)
ax1.set_ylabel("Share of TSMC Wafer Revenue (%)", fontsize=9.5, color=NAVY, fontweight="bold")
ax1.set_xticks(tick_idx)
ax1.set_xticklabels([q_labels[i] for i in tick_idx], fontsize=8.5, color=TEXT_DARK)
ax1.yaxis.set_major_formatter(mtick.PercentFormatter(decimals=0))
ax1.spines["top"].set_visible(False)
ax2 = ax1.twinx()
ax2.plot(x, df["tsmc_rev_busd"], color="#0F2944", marker="o", markersize=4.5, linewidth=2.2, linestyle="-", label="TSMC Revenue ($B)")
ax2.plot(x, df["tsmc_rev_busd"], color="#FFFFFF", marker="o", markersize=2.0, linewidth=0)
ax2.set_ylim(0, 56)
ax2.set_ylabel("TSMC Quarterly Revenue ($B)", fontsize=9.5, color=NAVY, fontweight="bold")
ax2.spines["top"].set_visible(False)
ax2.grid(False)
ax2.annotate(
    f"${df['tsmc_rev_busd'].iloc[-1]:.1f}B\n({int(df['tsmc_advanced_7nm_below_pct'].iloc[-1])}% <=7nm)",
    xy=(n_q - 1, df["tsmc_rev_busd"].iloc[-1]),
    xytext=(n_q - 4.6, 48.5),
    fontsize=8.5, fontweight="bold", color=NAVY,
    bbox=dict(boxstyle="round,pad=0.3", fc="#E6F2FB", ec=BLUE, lw=0.8),
    arrowprops=dict(arrowstyle="->", color=BLUE, lw=1.0),
)
ax1.set_title(
    f"TSMC Advanced Node Share Rose from {int(df['tsmc_advanced_7nm_below_pct'].iloc[0])}% to {int(df['tsmc_advanced_7nm_below_pct'].iloc[-1])}% (Q1 2022 - Q3 2026)",
    fontsize=10.8, fontweight="bold", color=NAVY, pad=12, loc="left",
)
h1, l1 = ax1.get_legend_handles_labels()
h2, l2 = ax2.get_legend_handles_labels()
ax1.legend(h1 + h2, l1 + l2, loc="upper left", ncol=3, frameon=True, facecolor="#FFFFFF", edgecolor=GRID_GRAY, fontsize=7.8)
plt.tight_layout()
plt.savefig(os.path.join(charts_dir, "chart1_tsmc_node_concentration.png"), dpi=300)
plt.close()

# CHART 2: Gross Margin Divergence (TSMC vs Qualcomm)
fig, ax = plt.subplots(figsize=(8.6, 4.3), dpi=300)
ax.plot(x, df["tsmc_gross_margin_pct"], color=NAVY, marker="o", markersize=5, linewidth=2.5, label="TSMC Gross Margin (%)")
ax.plot(x, df["qcom_gross_margin_pct"], color=BLUE, marker="s", markersize=5, linewidth=2.5, label="Qualcomm Gross Margin (%)")
ax.fill_between(
    x, df["qcom_gross_margin_pct"], df["tsmc_gross_margin_pct"],
    where=(df["tsmc_gross_margin_pct"] >= df["qcom_gross_margin_pct"]),
    color=CYAN, alpha=0.22, interpolate=True, label="TSMC Margin Above Qualcomm",
)
ax.fill_between(
    x, df["qcom_gross_margin_pct"], df["tsmc_gross_margin_pct"],
    where=(df["tsmc_gross_margin_pct"] < df["qcom_gross_margin_pct"]),
    color=PALE_BLUE, alpha=0.30, interpolate=True,
)
ax.annotate(
    f"TSMC peak {df['tsmc_gross_margin_pct'].max():.1f}%\n(Q2 2026)",
    xy=(17, float(df["tsmc_gross_margin_pct"].max())), xytext=(12.2, 67.2),
    fontsize=8.3, fontweight="bold", color=NAVY,
    bbox=dict(boxstyle="round,pad=0.25", fc="#F4F7FA", ec=NAVY, lw=0.7),
    arrowprops=dict(arrowstyle="->", color=NAVY, lw=1.0),
)
ax.annotate(
    f"Qualcomm {df['qcom_gross_margin_pct'].iloc[-1]:.1f}%\nSpread: +{df['gm_spread_tsmc_minus_qcom_pp'].iloc[-1]:.1f} pp",
    xy=(18, float(df["qcom_gross_margin_pct"].iloc[-1])), xytext=(12.5, 48.2),
    fontsize=8.3, fontweight="bold", color=BLUE,
    bbox=dict(boxstyle="round,pad=0.25", fc="#E6F2FB", ec=BLUE, lw=0.7),
    arrowprops=dict(arrowstyle="->", color=BLUE, lw=1.0),
)
ax.set_ylim(46, 72)
ax.set_ylabel("Gross Margin (%)", fontsize=9.5, color=NAVY, fontweight="bold")
ax.set_xticks(tick_idx)
ax.set_xticklabels([q_labels[i] for i in tick_idx], fontsize=8.5, color=TEXT_DARK)
ax.yaxis.set_major_formatter(mtick.PercentFormatter(decimals=0))
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)
ax.set_title(
    f"TSMC and Qualcomm Gross Margins Diverged to a +{df['gm_spread_tsmc_minus_qcom_pp'].iloc[-1]:.1f} pp Spread",
    fontsize=10.8, fontweight="bold", color=NAVY, pad=10, loc="left",
)
ax.legend(loc="upper left", frameon=True, facecolor="#FFFFFF", edgecolor=GRID_GRAY, fontsize=8.5)
plt.tight_layout()
plt.savefig(os.path.join(charts_dir, "chart2_margin_divergence.png"), dpi=300)
plt.close()

# CHART 3: Qualcomm Inventory Dollars ($B) vs DIO Days & QCT Revenue
fig, ax1 = plt.subplots(figsize=(8.6, 4.3), dpi=300)
bars = ax1.bar(x, df["qcom_inventory_musd"] / 1000.0, width=0.62, color=PALE_BLUE, edgecolor=BLUE, linewidth=0.6, label="Qualcomm Inventory ($B)")
bars[-1].set_facecolor(BLUE)
bars[-2].set_facecolor(BLUE)
ax1.set_ylim(0, 10.6)
ax1.set_ylabel("Ending Inventory ($B)", fontsize=9.5, color=MID_BLUE, fontweight="bold")
ax1.set_xticks(tick_idx)
ax1.set_xticklabels([q_labels[i] for i in tick_idx], fontsize=8.5, color=TEXT_DARK)
ax1.spines["top"].set_visible(False)
ax2 = ax1.twinx()
ax2.plot(x, df["qcom_dio_days"], color=NAVY, marker="o", markersize=5, linewidth=2.4, label="Days of Inventory Outstanding (DIO)")
ax2.axhline(120, color=SLATE, linestyle=":", linewidth=1.1, label="120-Day Reference Band")
ax2.set_ylim(70, 185)
ax2.set_ylabel("DIO (Days)", fontsize=9.5, color=NAVY, fontweight="bold")
ax2.spines["top"].set_visible(False)
ax2.grid(False)
dio_q2_2023 = float(df.loc[df["calendar_quarter"] == "Q2 2023", "qcom_dio_days"].iloc[0])
dio_q2_2026 = float(q2_2026["qcom_dio_days"])
inv_q2_2026_b = float(q2_2026["qcom_inventory_musd"]) / 1000.0
inv_q3_2026_b = float(q3_2026["qcom_inventory_musd"]) / 1000.0
ax2.annotate(
    f"Cycle 1 DIO peak\n{dio_q2_2023:.1f}d (Q2 '23)",
    xy=(5, dio_q2_2023), xytext=(1.5, 169),
    fontsize=8.2, fontweight="bold", color=NAVY,
    bbox=dict(boxstyle="round,pad=0.25", fc="#F4F7FA", ec=NAVY, lw=0.7),
    arrowprops=dict(arrowstyle="->", color=NAVY, lw=1.0),
)
ax2.annotate(
    f"DIO peak {dio_q2_2026:.1f}d\nQ2 2026, ${inv_q2_2026_b:.3f}B inv",
    xy=(17, dio_q2_2026), xytext=(10.6, 172),
    fontsize=8.0, fontweight="bold", color=NAVY,
    bbox=dict(boxstyle="round,pad=0.25", fc="#E6F2FB", ec=BLUE, lw=0.7),
    arrowprops=dict(arrowstyle="->", color=BLUE, lw=1.0),
)
ax1.annotate(
    f"Inventory peak\n${inv_q3_2026_b:.2f}B (Q3 '26)",
    xy=(18, inv_q3_2026_b), xytext=(13.4, 9.55),
    fontsize=8.0, fontweight="bold", color=MID_BLUE,
    bbox=dict(boxstyle="round,pad=0.25", fc="#F4F7FA", ec=MID_BLUE, lw=0.7),
    arrowprops=dict(arrowstyle="->", color=MID_BLUE, lw=1.0),
)
ax1.set_title(
    f"Qualcomm Inventory Reached ${inv_q3_2026_b:.2f}B in Q3 2026 After Two DIO Peaks",
    fontsize=10.6, fontweight="bold", color=NAVY, pad=10, loc="left",
)
h1, l1 = ax1.get_legend_handles_labels()
h2, l2 = ax2.get_legend_handles_labels()
ax1.legend(h1 + h2, l1 + l2, loc="lower right", frameon=True, facecolor="#FFFFFF", edgecolor=GRID_GRAY, fontsize=8.0)
plt.tight_layout()
plt.savefig(os.path.join(charts_dir, "chart3_qcom_inventory_dio_cycle.png"), dpi=300)
plt.close()

# CHART 4: Qualcomm QCT Revenue Mix Shift (Handsets vs RFFE vs Automotive vs IoT)
fig, ax = plt.subplots(figsize=(8.6, 4.3), dpi=300)
hand_b = df["qcom_qct_handsets_musd"].values / 1000.0
rffe_b = df["qcom_qct_rffe_musd"].values / 1000.0
iot_b = df["qcom_qct_iot_musd"].values / 1000.0
auto_b = df["qcom_qct_automotive_musd"].values / 1000.0
ax.bar(x, hand_b, width=0.68, color=NAVY, label="QCT Handsets ($B)")
ax.bar(x, rffe_b, bottom=hand_b, width=0.68, color=PALE_BLUE, label="QCT RFFE ($B, FY22 only)")
b_hr = hand_b + rffe_b
ax.bar(x, iot_b, bottom=b_hr, width=0.68, color=CYAN, label="QCT IoT ($B)")
b_hri = b_hr + iot_b
ax.bar(x, auto_b, bottom=b_hri, width=0.68, color=BLUE, label="QCT Automotive ($B)")
ax.set_ylim(0, 13.0)
ax.set_ylabel("QCT Segment Revenue ($B)", fontsize=9.5, color=NAVY, fontweight="bold")
ax.set_xticks(tick_idx)
ax.set_xticklabels([q_labels[i] for i in tick_idx], fontsize=8.5, color=TEXT_DARK)
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)
auto_growth = summary["qcom_auto_growth_x"]
auto_share = summary["qcom_auto_share_latest_pct"]
ax.annotate(
    f"Automotive grew {auto_growth:.2f}x\n${summary['qcom_auto_start_musd']/1000:.2f}B to ${summary['qcom_auto_latest_musd']/1000:.2f}B ({auto_share:.1f}% of QCT)",
    xy=(18, float(df["qcom_qct_rev_musd"].iloc[-1]) / 1000.0), xytext=(9.6, 11.15),
    fontsize=8.3, fontweight="bold", color=BLUE,
    bbox=dict(boxstyle="round,pad=0.28", fc="#E6F2FB", ec=BLUE, lw=0.8),
    arrowprops=dict(arrowstyle="->", color=BLUE, lw=1.0),
)
ax.set_title(
    f"QCT Automotive Rose {auto_growth:.2f}x to {auto_share:.1f}% of Chip Revenue",
    fontsize=10.6, fontweight="bold", color=NAVY, pad=10, loc="left",
)
ax.legend(loc="upper left", ncol=2, frameon=True, facecolor="#FFFFFF", edgecolor=GRID_GRAY, fontsize=8.0)
ax.text(
    0.0, -0.18,
    "Q1-Q3 2022 include separately reported RFFE so the stack equals QCT revenue. From Q4 2022, RFFE is folded into Handsets, Automotive, and IoT. Handset share uses handsets / QCT.",
    transform=ax.transAxes, fontsize=7.2, color=SLATE,
)
plt.tight_layout()
plt.savefig(os.path.join(charts_dir, "chart4_qct_mix_automotive_shift.png"), dpi=300, bbox_inches="tight")
plt.close()

# CHART 5: Monte Carlo Yield-to-Ship & OSAT Lead-Time Stress-Test (2 Panels)
fig, (axL, axR) = plt.subplots(1, 2, figsize=(9.2, 4.2), dpi=300, gridspec_kw={"width_ratios": [1.25, 1.0]})
scen_names = ["Baseline\nNormal", "Foundry Yield\nDip (3-8 pp)", "OSAT/CoWoS\nDelay (2-4 wk)", "Compound\nShock"]
scen_keys = ["Baseline Normal Ops", "Foundry Yield Dip (3-8 pp)", "OSAT/CoWoS Delay (2-4 wk)", "Compound Shock (Yield + Delay)"]
means = [mc_main[k]["mean_rev_at_risk_musd"] for k in scen_keys]
p95s = [mc_main[k]["p95_rev_at_risk_musd"] for k in scen_keys]
y_pos = np.arange(len(scen_names))
h_bar = 0.34
axL.barh(y_pos + h_bar / 2, means, height=h_bar, color=BLUE, label="Mean Revenue-at-Risk ($M)")
axL.barh(y_pos - h_bar / 2, p95s, height=h_bar, color=NAVY, label="P95 Tail Risk ($M)")
for i, (m, p95) in enumerate(zip(means, p95s)):
    axL.text(m + 22, y_pos[i] + h_bar / 2, f"${m:,.0f}M", va="center", fontsize=8.2, color=BLUE, fontweight="bold")
    axL.text(p95 + 22, y_pos[i] - h_bar / 2, f"${p95:,.0f}M", va="center", fontsize=8.2, color=NAVY, fontweight="bold")
axL.set_yticks(y_pos)
axL.set_yticklabels(scen_names, fontsize=8.5, color=TEXT_DARK, fontweight="bold")
axL.set_xlim(0, max(p95s) * 1.28)
axL.set_xlabel("Quarterly QCT Revenue-at-Risk ($M)", fontsize=8.8, color=NAVY, fontweight="bold")
axL.set_title("Simulated QCT Revenue-at-Risk (10,000 Runs, 10-Day Buffer)", fontsize=9.6, fontweight="bold", color=NAVY, loc="left")
axL.spines["top"].set_visible(False)
axL.spines["right"].set_visible(False)
axL.legend(loc="lower right", frameon=True, facecolor="#FFFFFF", edgecolor=GRID_GRAY, fontsize=7.6)

fills_mean = [mc_main[k]["mean_fill_rate_pct"] for k in scen_keys]
fills_p05 = [mc_main[k]["p05_fill_rate_pct"] for k in scen_keys]
axR.bar(y_pos - 0.19, fills_mean, width=0.35, color=CYAN, edgecolor=MID_BLUE, linewidth=0.6, label="Mean Fill Rate (%)")
axR.bar(y_pos + 0.19, fills_p05, width=0.35, color=NAVY, label="P05 Worst-Case (%)")
for i, (fm, f5) in enumerate(zip(fills_mean, fills_p05)):
    axR.text(y_pos[i] - 0.19, fm + 0.5, f"{fm:.0f}%" if fm >= 99.95 else f"{fm:.1f}%", ha="center", fontsize=7.2, color=MID_BLUE, fontweight="bold")
    axR.text(y_pos[i] + 0.19, f5 + 0.5, f"{f5:.0f}%" if f5 >= 99.95 else f"{f5:.1f}%", ha="center", fontsize=7.2, color=NAVY, fontweight="bold")
axR.set_xticks(y_pos)
axR.set_xticklabels(["Base", "Yield", "OSAT", "Both"], fontsize=8.5, color=TEXT_DARK, fontweight="bold")
axR.set_ylim(70, 106)
axR.set_ylabel("Quarterly Order Fill Rate (%)", fontsize=8.8, color=NAVY, fontweight="bold")
axR.set_title("Simulated Fill Rate Impact (FY26 Baseline)", fontsize=9.8, fontweight="bold", color=NAVY, loc="left")
axR.spines["top"].set_visible(False)
axR.spines["right"].set_visible(False)
axR.legend(loc="lower left", frameon=True, facecolor="#FFFFFF", edgecolor=GRID_GRAY, fontsize=7.6)
fig.text(
    0.01, -0.02,
    f"OSAT vs yield mean ratio is {osat_yield_ratio_10d:.1f}x only under the assumed 10-day fungible buffer. A 2-4 week OSAT delay may defer revenue across quarters.",
    fontsize=7.4, color=SLATE,
)
plt.tight_layout()
plt.savefig(os.path.join(charts_dir, "chart5_monte_carlo_yield_risk.png"), dpi=300, bbox_inches="tight")
plt.close()
print("Saved all 5 charts at 300 DPI in", charts_dir)
