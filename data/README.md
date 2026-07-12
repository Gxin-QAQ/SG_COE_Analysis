<p align="center">
  🇨🇳 中文 &nbsp;|&nbsp; 🌍 <a href="README_EN.md">English</a>
</p>

# 数据说明

本项目使用的所有数据均来自新加坡政府官方开放平台 **data.gov.sg**，遵循新加坡开放数据许可（Open Data Licence），可免费下载、复现与引用。

---

## 数据文件

### 1. `raw/coe_bidding_results.csv`

- **来源**：新加坡陆路交通管理局（Land Transport Authority, LTA）
- **数据集页面**：https://data.gov.sg/datasets/d_69b3380ad7e51aff3a7dcc84eba52b8a/view
- **数据集 ID**：`d_69b3380ad7e51aff3a7dcc84eba52b8a`
- **内容**：每次 COE 投标的结果
- **字段说明**：
  - `month`：月份（YYYY-MM）
  - `bidding_no`：当月第几次投标（1 或 2）
  - `vehicle_class`：车辆类别（Category A / B / C / D / E）
  - `quota`：该类别本次投标的配额数量
  - `bids_success`：成功投标数
  - `bids_received`：收到投标数
  - `premium`：COE 成交价格（新加坡元 SGD）
- **时间范围**：2010-01 至 2026-07
- **下载方式**：`python data_collection/fetch_coe.py`

### 2. `raw/median_income.csv`

- **来源**：新加坡人力部（Ministry of Manpower, MOM）
- **数据集页面**：https://data.gov.sg/datasets/d_9cd9c40f22a4e45cac8f8b9d895fd5ce/view
- **数据集 ID**：`d_9cd9c40f22a4e45cac8f8b9d895fd5ce`
- **内容**：全职居民雇员月收入中位数
- **字段说明**：
  - `year`：年份
  - `median_income_incl_emp_cpf`：含雇主/平台运营商 CPF 供款的月收入中位数
  - `median_income_excl_emp_cpf`：不含雇主/平台运营商 CPF 供款的月收入中位数
- **时间范围**：2001 至 2025
- **下载方式**：`python data_collection/fetch_income.py`

### 3. `raw/macro_controls.csv`

- **来源**：新加坡统计局（SingStat）
- **生成方式**：`python data_collection/fetch_macro.py`
- **内容**：年度名义 GDP、总人口，用于需求侧控制变量
- **字段说明**：
  - `year`：年份
  - `gdp_current_millions`：按现价计算的 GDP（百万新元）
  - `total_population`：新加坡年中总人口
- **时间范围**：1960 至 2025
- **下载方式**：`python data_collection/fetch_macro.py`

### 4. `processed/coe_panel.csv`

- **生成方式**：`python src/build_panel.py`
- **说明**：在原始 COE 数据基础上清洗、构建时间变量、生成对数与衍生变量后的分析面板。

---

## 引用格式

若在其他研究中使用本数据，建议引用：

- Land Transport Authority. (2026). *COE Bidding Results / Prices* [Dataset]. data.gov.sg. https://data.gov.sg/datasets/d_69b3380ad7e51aff3a7dcc84eba52b8a/view
- Ministry of Manpower. (2026). *Median Gross Monthly Income From Employment of Full-Time Employed Residents (Total)* [Dataset]. data.gov.sg. https://data.gov.sg/datasets/d_9cd9c40f22a4e45cac8f8b9d895fd5ce/view
