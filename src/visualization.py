#!/usr/bin/env python3
# COE figures. Run as a script to regenerate figures/*.
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import statsmodels.formula.api as smf
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
PANEL_FILE = PROJECT_ROOT / "data" / "processed" / "coe_panel.csv"
FIG_DIR = PROJECT_ROOT / "figures"

# Light background, professional colors (tableau palette prints fine in greyscale).
plt.rcParams.update({
    "figure.facecolor": "white",
    "axes.facecolor": "white",
    "axes.edgecolor": "#333333",
    "axes.labelcolor": "#333333",
    "xtick.color": "#333333",
    "ytick.color": "#333333",
    "text.color": "#333333",
    "axes.grid": True,
    "grid.alpha": 0.3,
    "grid.color": "#aaaaaa",
    "font.size": 10,
})

COLORS = {
    "Category A": "#d62728",
    "Category B": "#1f77b4",
    "Category E": "#2ca02c",
    "Category C": "#ff7f0e",
    "Category D": "#9467bd",
}


def load_panel():
    df = pd.read_csv(PANEL_FILE, encoding="utf-8-sig", low_memory=False)
    df["year"] = df["year"].astype(int)
    df["month_num"] = df["month_num"].astype(int)
    df["period"] = df["year"] + (df["month_num"] - 1) / 12 + (df["bidding_no"] - 1) / 24
    return df


def savefig(fig, name):
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    path = FIG_DIR / name
    fig.savefig(path, dpi=200, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"Saved: {path}")


def fig1_premium_trends(df):
    fig, ax = plt.subplots(figsize=(11, 5.5))
    for cat in ["Category A", "Category B", "Category E"]:
        sub = df[df["vehicle_class"] == cat].sort_values("period")
        ax.plot(sub["period"], sub["premium"] / 1000, label=cat, color=COLORS[cat], linewidth=1.3)
    ax.set_xlabel("Year", fontsize=11)
    ax.set_ylabel("COE Premium (thousand SGD)", fontsize=11)
    ax.set_title("Singapore COE Premiums by Category (2010–2026)", fontsize=13, fontweight="bold")
    ax.legend(loc="upper left", frameon=True, facecolor="white")
    ax.set_xlim(df["period"].min(), df["period"].max())
    savefig(fig, "fig1_premium_trends.png")


def fig2_quota_trends(df):
    fig, ax = plt.subplots(figsize=(11, 5.5))
    for cat in ["Category A", "Category B", "Category E"]:
        sub = df[df["vehicle_class"] == cat].sort_values("period")
        ax.plot(sub["period"], sub["quota"], label=cat, color=COLORS[cat], linewidth=1.3)
    ax.set_xlabel("Year", fontsize=11)
    ax.set_ylabel("COE Quota", fontsize=11)
    ax.set_title("Singapore COE Quota Supply by Category (2010–2026)", fontsize=13, fontweight="bold")
    ax.legend(loc="upper left", frameon=True, facecolor="white")
    ax.set_xlim(df["period"].min(), df["period"].max())
    savefig(fig, "fig2_quota_trends.png")


def fig3_elasticity_coefficients(df):
    """Bar plot of main ln_quota coefficients."""
    models = {
        "A+B pooled\n(cluster SE)": smf.ols(
            "ln_premium ~ ln_quota + C(vehicle_class) + C(year) + C(month_num)",
            data=df[df["vehicle_class"].isin(["Category A", "Category B"])],
        ).fit(cov_type="cluster", cov_kwds={"groups": df[df["vehicle_class"].isin(["Category A", "Category B"])]["vehicle_class"]}),
        "A+B+E pooled\n(cluster SE)": smf.ols(
            "ln_premium ~ ln_quota + C(vehicle_class) + C(year) + C(month_num)",
            data=df[df["vehicle_class"].isin(["Category A", "Category B", "Category E"])],
        ).fit(cov_type="cluster", cov_kwds={"groups": df[df["vehicle_class"].isin(["Category A", "Category B", "Category E"])]["vehicle_class"]}),
        "Category A\n(HAC SE)": smf.ols(
            "ln_premium ~ ln_quota + C(year) + C(month_num)",
            data=df[df["vehicle_class"] == "Category A"],
        ).fit(cov_type="HAC", cov_kwds={"maxlags": 6}),
        "Category B\n(HAC SE)": smf.ols(
            "ln_premium ~ ln_quota + C(year) + C(month_num)",
            data=df[df["vehicle_class"] == "Category B"],
        ).fit(cov_type="HAC", cov_kwds={"maxlags": 6}),
    }

    labels = list(models.keys())
    coefs = [m.params["ln_quota"] for m in models.values()]
    errs = [1.96 * m.bse["ln_quota"] for m in models.values()]

    fig, ax = plt.subplots(figsize=(9, 5.5))
    x = np.arange(len(labels))
    bars = ax.bar(x, coefs, color="#1f77b4", edgecolor="#333333", linewidth=0.8)
    ax.errorbar(x, coefs, yerr=errs, fmt="none", color="#333333", capsize=4, capthick=1.2)
    ax.axhline(0, color="#333333", linewidth=0.8)
    ax.set_xticks(x)
    ax.set_xticklabels(labels, fontsize=9)
    ax.set_ylabel("Coefficient on ln(Quota)", fontsize=11)
    ax.set_title("Quota Elasticity of COE Premiums", fontsize=13, fontweight="bold")
    ax.set_ylim(min(0, min(coefs) - max(errs) - 0.05), 0.1)
    # annotate stars
    for i, m in enumerate(models.values()):
        p = m.pvalues["ln_quota"]
        stars = "***" if p < 0.01 else "**" if p < 0.05 else "*" if p < 0.10 else ""
        ax.text(i, coefs[i] - errs[i] - 0.03, stars, ha="center", fontsize=12, color="#d62728")
    savefig(fig, "fig3_elasticity_coefficients.png")


def fig4_heterogeneity(df):
    """Category-specific quota elasticities from separate regressions."""
    cats = ["Category A", "Category B", "Category E"]
    coefs = []
    errs = []
    for cat in cats:
        sub = df[df["vehicle_class"] == cat].copy()
        model = smf.ols(
            "ln_premium ~ ln_quota + C(year) + C(month_num)",
            data=sub,
        ).fit(cov_type="HAC", cov_kwds={"maxlags": 6})
        coefs.append(model.params["ln_quota"])
        errs.append(1.96 * model.bse["ln_quota"])

    fig, ax = plt.subplots(figsize=(7, 5))
    x = np.arange(len(cats))
    ax.bar(x, coefs, color=[COLORS[c] for c in cats], edgecolor="#333333", linewidth=0.8)
    ax.errorbar(x, coefs, yerr=errs, fmt="none", color="#333333", capsize=4, capthick=1.2)
    ax.axhline(0, color="#333333", linewidth=0.8)
    ax.set_xticks(x)
    ax.set_xticklabels(cats)
    ax.set_ylabel("Category-specific quota elasticity", fontsize=11)
    ax.set_title("Quota Elasticity by Vehicle Category", fontsize=13, fontweight="bold")
    ax.set_ylim(min(0, min(coefs) - max(errs) - 0.05), 0.1)
    savefig(fig, "fig4_heterogeneity.png")


def fig5_event_study(df):
    a = df[df["vehicle_class"] == "Category A"].copy()

    # 2020 event study
    a["event_2020"] = (a["year"] == 2020).astype(int)
    a["event_2021"] = (a["year"] == 2021).astype(int)
    m1 = smf.ols(
        "ln_premium ~ event_2020 + event_2021 + ln_quota + C(month_num)",
        data=a,
    ).fit(cov_type="HAC", cov_kwds={"maxlags": 6})

    # 2022-2024 tightening
    a["tight_2022"] = (a["year"] == 2022).astype(int)
    a["tight_2023"] = (a["year"] == 2023).astype(int)
    a["tight_2024"] = (a["year"] == 2024).astype(int)
    m2 = smf.ols(
        "ln_premium ~ tight_2022 + tight_2023 + tight_2024 + ln_quota + C(month_num)",
        data=a,
    ).fit(cov_type="HAC", cov_kwds={"maxlags": 6})

    # Plot coefficients with 95% CI
    labels1 = ["2020", "2021"]
    coefs1 = [m1.params[f"event_{y}"] for y in [2020, 2021]]
    errs1 = [1.96 * m1.bse[f"event_{y}"] for y in [2020, 2021]]

    labels2 = ["2022", "2023", "2024"]
    coefs2 = [m2.params[f"tight_{y}"] for y in [2022, 2023, 2024]]
    errs2 = [1.96 * m2.bse[f"tight_{y}"] for y in [2022, 2023, 2024]]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5), sharey=True)
    x1 = np.arange(len(labels1))
    ax1.bar(x1, coefs1, color="#d62728", edgecolor="#333333", linewidth=0.8)
    ax1.errorbar(x1, coefs1, yerr=errs1, fmt="none", color="#333333", capsize=4, capthick=1.2)
    ax1.axhline(0, color="#333333", linewidth=0.8)
    ax1.set_xticks(x1)
    ax1.set_xticklabels(labels1)
    ax1.set_ylabel("Level shift in ln(COE premium)", fontsize=11)
    ax1.set_title("2020–2021 Supply Disruption\n(Category A)", fontsize=12, fontweight="bold")

    x2 = np.arange(len(labels2))
    ax2.bar(x2, coefs2, color="#d62728", edgecolor="#333333", linewidth=0.8)
    ax2.errorbar(x2, coefs2, yerr=errs2, fmt="none", color="#333333", capsize=4, capthick=1.2)
    ax2.axhline(0, color="#333333", linewidth=0.8)
    ax2.set_xticks(x2)
    ax2.set_xticklabels(labels2)
    ax2.set_title("2022–2024 Tightening Cycle\n(Category A)", fontsize=12, fontweight="bold")

    fig.suptitle("Event-Study Level Shifts in COE Premiums", fontsize=13, fontweight="bold", y=1.02)
    savefig(fig, "fig5_event_study.png")


def fig6_affordability(df):
    income_path = PROJECT_ROOT / "data" / "raw" / "median_income.csv"
    if not income_path.exists():
        print(f"Income data not found at {income_path}; skipping fig6.")
        return

    inc = pd.read_csv(income_path, encoding="utf-8-sig")
    inc["year"] = inc["year"].astype(int)
    inc["median_income"] = inc["median_income_incl_emp_cpf"].astype(float)

    a = df[df["vehicle_class"] == "Category A"].copy()
    a = a.merge(inc[["year", "median_income"]], on="year", how="left")
    a["coe_months_income"] = a["premium"] / a["median_income"]

    summary = a.groupby("year").agg(
        mean_premium=("premium", "mean"),
        mean_coe_months=("coe_months_income", "mean"),
    ).reset_index()

    fig, ax1 = plt.subplots(figsize=(10, 5.5))
    ax1.bar(summary["year"], summary["mean_coe_months"], color="#d62728", edgecolor="#333333", linewidth=0.8, alpha=0.8)
    ax1.set_xlabel("Year", fontsize=11)
    ax1.set_ylabel("Category A COE Premium / Median Monthly Income", fontsize=11, color="#d62728")
    ax1.tick_params(axis="y", labelcolor="#d62728")
    ax1.set_title("COE Affordability: Premium as Months of Median Income", fontsize=13, fontweight="bold")
    ax1.set_xticks(summary["year"])
    ax1.set_xticklabels(summary["year"], rotation=45, ha="right")

    ax2 = ax1.twinx()
    ax2.plot(summary["year"], summary["mean_premium"] / 1000, color="#1f77b4", marker="o", linewidth=1.5, markersize=4, label="Mean premium (k SGD)")
    ax2.set_ylabel("Mean COE Premium (thousand SGD)", fontsize=11, color="#1f77b4")
    ax2.tick_params(axis="y", labelcolor="#1f77b4")

    lines1, labels1 = ax1.get_legend_handles_labels()
    lines2, labels2 = ax2.get_legend_handles_labels()
    ax1.legend(lines1 + lines2, labels1 + labels2, loc="upper left", frameon=True, facecolor="white")
    savefig(fig, "fig6_affordability.png")


def fig7_did_2022(df):
    """Visualise the DiD around the May 2022 EV reclassification (A vs E)."""
    sub = df[df["vehicle_class"].isin(["Category A", "Category E"])].copy()
    sub["post_may2022"] = (
        (sub["year"] > 2022)
        | ((sub["year"] == 2022) & (sub["month_num"] >= 5))
    ).astype(int)

    # Monthly means by group and post indicator
    monthly = sub.groupby(["year", "month_num", "vehicle_class", "post_may2022"])["premium"].mean().reset_index()
    monthly["period"] = (
        monthly["year"]
        + (monthly["month_num"] - 1) / 12
    )

    fig, ax = plt.subplots(figsize=(10, 5.5))
    colors = {"Category A": "#d62728", "Category E": "#1f77b4"}
    for cat in ["Category A", "Category E"]:
        for post in [0, 1]:
            s = monthly[(monthly["vehicle_class"] == cat) & (monthly["post_may2022"] == post)]
            marker = "o" if post == 0 else "s"
            label = f"{cat} {'pre-May 2022' if post == 0 else 'post-May 2022'}"
            ax.scatter(s["period"], s["premium"] / 1000, color=colors[cat], marker=marker, s=45, alpha=0.7, label=label)

    ax.axvline(2022 + 4/12, color="#333333", linestyle="--", linewidth=1.2, label="May 2022 cutoff")
    ax.set_xlabel("Year", fontsize=11)
    ax.set_ylabel("Mean COE Premium (thousand SGD)", fontsize=11)
    ax.set_title("Difference-in-Differences: May 2022 EV Reclassification", fontsize=13, fontweight="bold")
    ax.legend(loc="upper left", frameon=True, facecolor="white", fontsize=8)
    savefig(fig, "fig7_did_2022.png")


def main():
    df = load_panel()
    fig1_premium_trends(df)
    fig2_quota_trends(df)
    fig3_elasticity_coefficients(df)
    fig4_heterogeneity(df)
    fig5_event_study(df)
    fig6_affordability(df)
    fig7_did_2022(df)
    fig8_excess_demand(df)


def fig8_excess_demand(df):
    """Excess demand (bids received / quota) over time by category."""
    fig, ax = plt.subplots(figsize=(10, 5.5))
    for cat in ["Category A", "Category B", "Category E"]:
        sub = df[df["vehicle_class"] == cat].sort_values("period")
        ax.plot(sub["period"], sub["excess_demand"], label=cat, color=COLORS[cat], linewidth=1.2)
    ax.axhline(1, color="#333333", linestyle="--", linewidth=0.8, label="Bids = Quota")
    ax.set_xlabel("Year", fontsize=11)
    ax.set_ylabel("Excess Demand (bids / quota)", fontsize=11)
    ax.set_title("COE Auction Excess Demand by Category", fontsize=13, fontweight="bold")
    ax.legend(loc="upper left", frameon=True, facecolor="white")
    ax.set_ylim(0, 5)
    savefig(fig, "fig8_excess_demand.png")


if __name__ == "__main__":
    main()
