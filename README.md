<p align="center">
  🇨🇳 中文 &nbsp;|&nbsp; 🌍 <a href="README_EN.md">English</a>
</p>

# 新加坡拥车证（COE）配额机制分析

> **项目定位**：一个基于新加坡官方公开数据的实证分析项目，研究 COE 配额供给对拥车成本的影响。

---

## 研究问题

新加坡通过 Certificate of Entitlement（COE）配额拍卖机制限制车辆总量。本项目研究：

> **COE 配额供给减少，是否显著推高 COE 成交价格？不同车辆类别（A/B/E）的敏感性是否相同？**

这是应用经济学与产业组织中的经典问题：当政府人为收紧供给配额时，市场拍卖价格如何反映稀缺性溢价。

---

## 相关文献

COE 作为新加坡最具代表性的车辆调控政策，已有大量经济学研究。本项目在方法上参考以下文献：

- Koh, W. T. H., & Lee, D. (1994). The relative importance of stock and flow effects in pricing the market for Singapore's Certificates of Entitlement. *Economics Letters*, 45(4), 411-418.
- Chin, A., & Smith, P. (2015). Automobile ownership and the COE: A Singapore experience. *Economics of Transportation*, 4(4), 199-207.
- Koh, W. T. H. (2003). Control of vehicle ownership and market competition: The Certificate of Entitlement scheme in Singapore. *Transportation Research Part A*, 37(9), 735-757.
- Phang, S. Y., & Asane-Osei, F. (2007). Vehicle ownership and COE in Singapore: A temporal cause and effect analysis. *Journal of the Eastern Asia Society for Transportation Studies*, 7, 265-282.

这些研究为本项目的分析框架（配额-价格弹性、类别异质性、事件研究）提供了理论基础。

---

## 数据

全部数据来自新加坡政府官方公开数据平台 **data.gov.sg**，可公开下载、复现。

| 数据集 | 来源机构 | 数据集 ID | 内容 | 时间范围 |
|---|---|---|---|---|
| COE 投标结果 | LTA | `d_69b3380ad7e51aff3a7dcc84eba52b8a` | 每次投标的 quota、bids、premium | 2010-01 至 2026-07 |
| 居民收入中位数 | MOM | `d_9cd9c40f22a4e45cac8f8b9d895fd5ce` | 全职居民雇员月收入中位数 | 2001 至 2025 |
| 名义 GDP | SingStat | `d_d0db56a7c201c9a1e42c846d4fe6da8f` | 按现价计算的 GDP | 1960 至 2025 |
| 总人口 | SingStat | `d_3d227e5d9fdec73f3bcadce671c333a6` | 新加坡年中总人口 | 1950 至 2025 |

下载脚本：
- `data_collection/fetch_coe.py` — 下载 COE 投标数据
- `data_collection/fetch_income.py` — 下载居民收入数据
- `data_collection/fetch_macro.py` — 下载 GDP 与人口数据

---

## 方法

主要变量：
- `ln_premium`：COE 成交价格的自然对数
- `ln_quota`：COE 配额供给的自然对数
- 需求侧控制（年度）：`ln_gdp`（名义 GDP）、`ln_pop`（总人口）、`ln_income`（居民收入中位数）
- 固定效应：年份（`year`）、月份（`month`）、车辆类别（`vehicle_class`）
- 标准误：类别层面聚类（cluster）或 Newey-West HAC

分析内容：
1. **主效应**：`ln(premium) ~ ln(quota) + FE`，估计配额弹性。
2. **异质性**：区分 Category A、Category B、Category E。
3. **事件研究**：2020-2021 疫情冲击、2022-2024 紧缩周期。
4. **双重差分（DID）**：2022 年 5 月电动车功率阈值重新分类对 Category A（处理组）相对于 Category E（对照组）的影响。
5. **稳健性**：加入 GDP/人口/收入控制、剔除 2020 年、剔除 2022 年 5 月后样本、对 premium 做 1%/99% 缩尾处理。
6. **负担性**：计算 Category A COE 价格相当于居民月收入中位数的倍数。

---

## 复现步骤

```bash
# 1. 下载数据
python data_collection/fetch_coe.py
python data_collection/fetch_income.py
python data_collection/fetch_macro.py

# 2. 构建分析面板
python src/build_panel.py

# 3. 运行计量分析
python src/coe_analysis.py

# 4. 生成图表
python src/visualization.py
```

---

## 项目结构

```
SG_COE_Analysis/
├── data/
│   ├── raw/
│   │   ├── coe_bidding_results.csv      # 原始 COE 数据
│   │   ├── median_income.csv            # 原始收入数据
│   │   └── macro_controls.csv           # GDP + 人口数据
│   └── processed/
│       └── coe_panel.csv                # 清洗后的分析面板
├── data_collection/
│   ├── fetch_coe.py                     # COE 数据下载
│   ├── fetch_income.py                  # 收入数据下载
│   └── fetch_macro.py                   # 宏观控制变量下载
├── src/
│   ├── build_panel.py                   # 数据清洗与面板构建
│   ├── coe_analysis.py                  # 计量分析主脚本
│   └── visualization.py                 # 可视化
├── figures/                               # 图表输出
│   ├── fig1_premium_trends.png            # COE 成交价趋势
│   ├── fig2_quota_trends.png              # COE 配额趋势
│   ├── fig3_elasticity_coefficients.png # 主回归弹性系数
│   ├── fig4_heterogeneity.png           # 类别异质性
│   ├── fig5_event_study.png               # 事件研究
│   ├── fig6_affordability.png             # 负担性
│   ├── fig7_did_2022.png                  # 2022 年 EV 重新分类 DID
│   ├── fig8_excess_demand.png             # 超额需求
│   └── fig9_structural_breaks.png         # 结构断点检验（Chow test）
├── docs/
│   └── regression_results.txt           # 回归结果汇总
├── notebooks/
│   └── coe_analysis.ipynb               # 合并分析 notebook
├── README.md
├── README_EN.md
└── requirements.txt
```

---

## 主要结果摘要

（完整结果见 `docs/regression_results.txt`）

- **Category A + B pooled**：配额弹性约为 **−0.26**，在 1% 水平显著。
- **Category A 单独**：配额弹性约为 **−0.30**，在 1% 水平显著（HAC 标准误）。
- **Category B 单独**：配额弹性约为 **−0.44**，在 1% 水平显著，对配额变化最敏感。
- **Category E（Open）**：配额弹性约为 **−0.39**，在 1% 水平显著。
- **加入 GDP、人口、收入控制后**：A+B pooled 弹性为 **−0.27**，仍显著，说明核心结果对需求侧变量稳健。
- **2022-2024 紧缩周期**：在控制配额后，Category A 的 COE 溢价出现显著正向水平跃升。
- **DID（2022 年 5 月 EV 重新分类）**：Category A 相对于 Category E 的 premium 在事件后高出约 **6.4%**（p=0.03）。
- **负担性**：2023-2024 年 Category A 的 COE 价格相当于居民月收入中位数的 **18-20 个月**，创历史新高。
- **结构断点检验（Chow test）**：检验配额-价格弹性在 2020 年 1 月（新冠冲击）与 2022 年 5 月（电动车功率阈值重新分类）两个时点是否发生结构性突变。Category A 在 COVID 时点 Chow F=1.57（p=0.033）、EV 时点 Chow F=1.92（p=0.004）均显著，说明弹性在这两个时点确实发生了位移；Category B 在两个时点均不显著。

![COE 成交价趋势（Category A/B/E）](figures/fig1_premium_trends.png)
*图 1：2010–2026 年 COE 成交价走势。2021 年后 Category A/B 价格快速上行，是分析的核心对象。*

![结构断点检验（Chow test）](figures/fig9_structural_breaks.png)
*图 2：Category A 在两个断点（COVID-2020-01、EV 重新分类-2022-05）前后系数发生显著位移；Category B 不显著。详见 `docs/regression_results.txt` 第 7 节。*

---

## 局限性与说明

1. **COE 配额是政策决定变量**，并非外生随机冲击；本项目的估计应理解为“给定配额路径下的市场拍卖响应”，而非严格的因果政策效应。
2. 模型未纳入车辆需求侧的完整变量（如人口、GDP、公共交通可达性），可能遗漏同时影响配额与需求的宏观因素。
3. 2022 年 5 月 Category A/B 对电动车功率标准进行了调整，导致部分前后不可比，稳健性检验中已做剔除处理。

---

## 环境与依赖

使用 Conda 环境 `nlp-sentiment`：

```bash
conda activate nlp-sentiment
python src/coe_analysis.py
```

依赖列表见 `requirements.txt`。
