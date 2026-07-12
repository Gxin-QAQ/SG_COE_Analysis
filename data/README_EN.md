<p align="center">
  🇨🇳 <a href="README.md">中文</a> &nbsp;|&nbsp; 🌍 English
</p>

# Data Documentation

All data in this project come from the official Singapore open-data portal **data.gov.sg**, published under the Singapore Open Data Licence. They can be downloaded, reproduced, and cited freely.

---

## Data Files

### 1. `raw/coe_bidding_results.csv`

- **Source**: Land Transport Authority (LTA), Singapore
- **Dataset page**: https://data.gov.sg/datasets/d_69b3380ad7e51aff3a7dcc84eba52b8a/view
- **Dataset ID**: `d_69b3380ad7e51aff3a7dcc84eba52b8a`
- **Description**: Results of each COE bidding exercise
- **Columns**:
  - `month`: month of the exercise (YYYY-MM)
  - `bidding_no`: bidding exercise number within the month (1 or 2)
  - `vehicle_class`: vehicle category (Category A / B / C / D / E)
  - `quota`: number of COEs offered in this category
  - `bids_success`: number of successful bids
  - `bids_received`: number of bids received
  - `premium`: successful COE premium price (SGD)
- **Period**: 2010-01 to 2026-07
- **Download**: `python data_collection/fetch_coe.py`

### 2. `raw/median_income.csv`

- **Source**: Ministry of Manpower (MOM), Singapore
- **Dataset page**: https://data.gov.sg/datasets/d_9cd9c40f22a4e45cac8f8b9d895fd5ce/view
- **Dataset ID**: `d_9cd9c40f22a4e45cac8f8b9d895fd5ce`
- **Description**: Median gross monthly income of full-time employed residents
- **Columns**:
  - `year`: year
  - `median_income_incl_emp_cpf`: median income including employer / platform operator CPF contributions
  - `median_income_excl_emp_cpf`: median income excluding employer / platform operator CPF contributions
- **Period**: 2001 to 2025
- **Download**: `python data_collection/fetch_income.py`

### 3. `raw/macro_controls.csv`

- **Source**: Singapore Department of Statistics (SingStat)
- **Produced by**: `python data_collection/fetch_macro.py`
- **Description**: Annual nominal GDP and total population, used as demand-side controls
- **Columns**:
  - `year`: year
  - `gdp_current_millions`: GDP at current market prices (million SGD)
  - `total_population`: Singapore mid-year total population
- **Period**: 1960 to 2025
- **Download**: `python data_collection/fetch_macro.py`

### 4. `processed/coe_panel.csv`

- **Produced by**: `python src/build_panel.py`
- **Description**: Cleaned analysis panel with time variables, log-transformed variables, and derived indicators.

---

## Citation

When using these data in other research, please cite:

- Land Transport Authority. (2026). *COE Bidding Results / Prices* [Dataset]. data.gov.sg. https://data.gov.sg/datasets/d_69b3380ad7e51aff3a7dcc84eba52b8a/view
- Ministry of Manpower. (2026). *Median Gross Monthly Income From Employment of Full-Time Employed Residents (Total)* [Dataset]. data.gov.sg. https://data.gov.sg/datasets/d_9cd9c40f22a4e45cac8f8b9d895fd5ce/view
