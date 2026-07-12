<p align="center">
  🇨🇳 <a href="README.md">中文</a> &nbsp;|&nbsp; 🌍 English
</p>

# Singapore Certificate of Entitlement (COE) Quota Analysis

> **Project scope**: An empirical project using official Singapore open data to study how COE quota supply affects the cost of car ownership.

---

## Research Question

Singapore controls vehicle population through a Certificate of Entitlement (COE) auction system. This project asks:

> **Does a reduction in COE quota supply significantly raise COE premiums? Do the effects differ across vehicle categories?**

This is a classic applied-economics and industrial-organization question: when the government tightens a supply quota, how does the auction price reflect the resulting scarcity premium?

---

## Related Literature

The Singapore COE has been studied extensively in economics and transportation research. This project draws on the following literature:

- Koh, W. T. H., & Lee, D. (1994). The relative importance of stock and flow effects in pricing the market for Singapore's Certificates of Entitlement. *Economics Letters*, 45(4), 411-418.
- Chin, A., & Smith, P. (2015). Automobile ownership and the COE: A Singapore experience. *Economics of Transportation*, 4(4), 199-207.
- Koh, W. T. H. (2003). Control of vehicle ownership and market competition: The Certificate of Entitlement scheme in Singapore. *Transportation Research Part A*, 37(9), 735-757.
- Phang, S. Y., & Asane-Osei, F. (2007). Vehicle ownership and COE in Singapore: A temporal cause and effect analysis. *Journal of the Eastern Asia Society for Transportation Studies*, 7, 265-282.

These papers motivate the quota-price elasticity framework, category heterogeneity, and event-study analyses used here.

---

## Data

All data are downloaded from the official Singapore open-data portal **data.gov.sg** and are freely reproducible.

| Dataset | Agency | Dataset ID | Contents | Period |
|---|---|---|---|---|
| COE bidding results | LTA | `d_69b3380ad7e51aff3a7dcc84eba52b8a` | Quota, bids, premium | 2010-01 to 2026-07 |
| Median resident income | MOM | `d_9cd9c40f22a4e45cac8f8b9d895fd5ce` | Median gross monthly income of full-time employed residents | 2001 to 2025 |
| Nominal GDP | SingStat | `d_d0db56a7c201c9a1e42c846d4fe6da8f` | GDP at current market prices | 1960 to 2025 |
| Total population | SingStat | `d_3d227e5d9fdec73f3bcadce671c333a6` | Singapore mid-year total population | 1950 to 2025 |

Download scripts:
- `data_collection/fetch_coe.py` — download COE bidding data
- `data_collection/fetch_income.py` — download median income data
- `data_collection/fetch_macro.py` — download GDP and population data

---

## Methodology

Key variables:
- `ln_premium`: natural log of the COE premium (SGD)
- `ln_quota`: natural log of the COE quota supplied
- Demand-side controls (annual): `ln_gdp` (nominal GDP), `ln_pop` (total population), `ln_income` (median resident income)
- Fixed effects: year, month, vehicle category
- Standard errors: clustered by category or Newey-West HAC

Analyses:
1. **Main effect**: `ln(premium) ~ ln(quota) + FE`, estimating the quota elasticity.
2. **Heterogeneity**: Category A, Category B, Category E.
3. **Event studies**: the 2020-2021 COVID disruption and the 2022-2024 tightening cycle.
4. **Difference-in-differences**: impact of the May 2022 EV power-threshold reclassification on Category A (treatment) relative to Category E (control).
5. **Robustness**: adding GDP/population/income controls, drop 2020, drop observations after the May 2022 reclassification, winsorize premium at 1% / 99%.
6. **Affordability**: express Category A COE premiums as multiples of median monthly income.

---

## Reproduction

```bash
# 1. Download data
python data_collection/fetch_coe.py
python data_collection/fetch_income.py
python data_collection/fetch_macro.py

# 2. Build the analysis panel
python src/build_panel.py

# 3. Run the econometric analysis
python src/coe_analysis.py

# 4. Generate figures
python src/visualization.py
```

---

## Repository Structure

```
SG_COE_Analysis/
├── data/
│   ├── raw/
│   │   ├── coe_bidding_results.csv      # raw COE data
│   │   ├── median_income.csv            # raw income data
│   │   └── macro_controls.csv           # GDP + population data
│   └── processed/
│       └── coe_panel.csv                # cleaned analysis panel
├── data_collection/
│   ├── fetch_coe.py                     # COE download
│   ├── fetch_income.py                  # income download
│   └── fetch_macro.py                   # macro controls download
├── src/
│   ├── build_panel.py                   # data cleaning and panel construction
│   ├── coe_analysis.py                  # econometric analysis
│   └── visualization.py                 # visualization
├── figures/                               # generated figures
│   ├── fig1_premium_trends.png            # COE premium trends
│   ├── fig2_quota_trends.png              # COE quota trends
│   ├── fig3_elasticity_coefficients.png # main regression elasticities
│   ├── fig4_heterogeneity.png           # category heterogeneity
│   ├── fig5_event_study.png               # event-study coefficients
│   ├── fig6_affordability.png             # affordability
│   ├── fig7_did_2022.png                  # 2022 EV reclassification DID
│   ├── fig8_excess_demand.png             # excess demand
│   └── fig9_structural_breaks.png         # structural-break test (Chow test)
├── docs/
│   └── regression_results.txt           # regression output summary
├── notebooks/
│   └── coe_analysis.ipynb               # merged analysis notebook
├── README.md
├── README_EN.md
└── requirements.txt
```

---

## Key Results

(See `docs/regression_results.txt` for the full output.)

- **Pooled Category A + B**: quota elasticity ≈ **−0.26**, significant at the 1% level.
- **Category A only**: quota elasticity ≈ **−0.30**, significant at the 1% level (HAC SE).
- **Category B only**: quota elasticity ≈ **−0.44**, significant at the 1% level and the most responsive to quota changes.
- **Category E (Open)**: quota elasticity ≈ **−0.39**, significant at the 1% level.
- **With GDP, population, and income controls**: A+B pooled elasticity is **−0.27**, still significant, confirming the core result is robust to demand-side variables.
- **2022-2024 tightening cycle**: even after controlling for quota, Category A premiums show large, positive level shifts.
- **DiD (May 2022 EV reclassification)**: Category A premiums rose by approximately **6.4%** relative to Category E (p=0.03).
- **Affordability**: in 2023-2024, Category A COE premiums exceeded **18-20 months** of median resident income, a historical high.
- **Structural-break tests (Chow test)**: we test whether the quota-premium elasticity shifted at two dates — January 2020 (COVID-19) and May 2022 (EV power-threshold reclassification). For Category A the Chow F is 1.57 (p=0.033) at COVID and 1.92 (p=0.004) at the EV reclassification, both significant; for Category B neither break is significant.

![COE premium trends by category](figures/fig1_premium_trends.png)
*Fig. 1: COE premium dynamics, 2010–2026. Category A/B prices surged after 2021, motivating the analysis.*

![Structural-break test results](figures/fig9_structural_breaks.png)
*Fig. 2: For Category A, the quota-premium elasticity shifts significantly at both break dates; Category B shows no structural break. See Section 7 of `docs/regression_results.txt`.*

---

## Limitations

1. COE quotas are policy-determined, not random shocks. The estimates should be read as “auction-market responses along a given quota path,” not as a clean causal policy effect.
2. The models do not include full demand-side controls (e.g., population, GDP, public-transit accessibility), so some macro confounders may remain.
3. The May 2022 reclassification of electric-vehicle power thresholds changed Category A/B boundaries, creating partial non-comparability; robustness checks exclude this period.

---

## Environment

Run in the `nlp-sentiment` Conda environment:

```bash
conda activate nlp-sentiment
python src/coe_analysis.py
```

Dependencies are listed in `requirements.txt`.
