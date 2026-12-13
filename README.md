# Data-Analytics-and-Machine-Learning-Project
Data Analytics and Machine Learning Project; focus on Climate Change and Women's Reproductive Health

# ClimateHer
Our prediction for the connection between climate change and women's reproductive health.

**Mapping climate vulnerability and maternal and reproductive health worldwide, 2010–2020**

ClimateHer looks at whether countries with greater climate exposure have worse pregnancy and birth outcomes. It also tests whether that relationship holds after accounting for economic development and healthcare access, and identifies the countries facing the heaviest combined burden.

## Research questions
1. Is greater climate exposure associated with worse pregnancy and birth outcomes across countries?
2. Does this relationship persist after accounting for differences in economic development and healthcare access?
3. Which countries face the greatest combined burden of climate exposure, adverse reproductive health outcomes, and limited adaptation capacity?

## Team

| Role | Responsibilities | Notebooks |
|---|---|---|
| Lera: Reproductive health data and statistical analysis | Clean and merge the preterm, stillbirth and births data; EDA; regression; technical write-up | `Reproductive_Health_Cleaning.ipynb`, `Reproductive_Health_Analysis.ipynb` |
| Barbare: Climate data and exploratory analysis | Clean the temperature and ND-GAIN data; climate–health EDA; priority categories for the dashboard | `climate_cleaning.ipynb`, `climate_health_eda.ipynb` |
| Janeeta: Socioeconomic data, integration and machine learning | World Bank indicators; master dataset; ML models; 2030 scenarios | `socioeconomic_data_cleaning.ipynb`, `creating_master.ipynb`, `initial_ML_regressions.ipynb`, `continued_ML_regressions.ipynb`, `predictions.ipynb` |
| Meriem: Interactive analytics application for everyday users | Creating webpage and merging everyone's results into one | [notebook placeholder]

## Repository structure

```
ClimateHer/
├── README.md
├── data/
│   ├── raw/                       # source files as downloaded
│   └── clean/                     # outputs of the cleaning notebooks
├── notebooks/
│   ├── 01_cleaning/
│   │   ├── Reproductive_Health_Cleaning.ipynb
│   │   ├── climate_cleaning.ipynb
│   │   └── socioeconomic_data_cleaning.ipynb
│   ├── 02_integration/
│   │   └── creating_master.ipynb
│   ├── 03_analysis/
│   │   ├── climate_health_eda.ipynb
│   │   └── Reproductive_Health_Analysis.ipynb
│   └── 04_machine_learning/
│       ├── initial_ML_regressions.ipynb
│       ├── continued_ML_regressions.ipynb
│       └── predictions.ipynb
├── figures/
└── results/
```

## Pipeline

Run the notebooks in this order. Each step needs the outputs of the step before it.

```
 Reproductive_Health_Cleaning ──► repro_health_clean.csv, births_clean.csv ─┐
 climate_cleaning ──────────────► climate.csv ───────────────────────────────┼──► creating_master ──► master_dataset.csv
 socioeconomic_data_cleaning ───► socioeconomic.csv ─────────────────────────┘            │
                                                                                          ▼
                    climate_health_eda · Reproductive_Health_Analysis · initial_ML_regressions
                                 · continued_ML_regressions · predictions
```

| Step | Notebook | Inputs | Outputs |
|---|---|---|---|
| 1a | `Reproductive_Health_Cleaning.ipynb` | `preterm_rates.csv`, `stillbirth_rate.csv`, `birth_count.csv` | `repro_health_clean.csv`, `births_clean.csv`, `data_dictionary.csv` |
| 1b | `climate_cleaning.ipynb` | FAOSTAT temperature, ND-GAIN zip, World Bank country list (downloaded automatically if missing) | `climate.csv` |
| 1c | `socioeconomic_data_cleaning.ipynb` | World Bank API (`wbgapi`) | `raw_socioeconomics.csv`, `socioeconomic.csv` |
| 2 | `creating_master.ipynb` | outputs of 1a–1c | `master_dataset.csv` (2,200 rows × 32 columns) |
| 3a | `climate_health_eda.ipynb` | `climate.csv`, `repro_health_clean.csv` | `climate_health_priority.csv` |
| 3b | `Reproductive_Health_Analysis.ipynb` | `master_dataset.csv` | `results/*.csv`, `figures/*.png` |
| 4a | `initial_ML_regressions.ipynb` | `master_dataset.csv` | `model_performance_results.csv`, `merged_dataset_with_predictions.csv`, `ml_deliverable_charts.png` |
| 4b | `continued_ML_regressions.ipynb` | `master_dataset.csv` | figures (in notebook) |
| 4c | `predictions.ipynb` | `master_dataset.csv` | `predictions_2030.csv` |

## Data sources

| Data | Source | Unit | Years used |
|---|---|---|---|
| Preterm birth rate | WHO/UNICEF national preterm birth estimates | % of live births | 2010–2020 |
| Stillbirth rate | UN Inter-agency Group for Child Mortality Estimation (UN IGME) | per 1,000 total births | 2010–2020 |
| Live births | UN World Population Prospects 2024, via Our World in Data | count | 2010–2020 |
| Temperature anomaly | FAOSTAT Temperature Change on Land, via KAPSARC | °C vs 1951–1980 baseline | 2006–2020 (for 5-year averages) |
| Climate vulnerability and readiness | ND-GAIN Country Index, 2026 release | index, 0–1 | 2010–2020 |
| Socioeconomic and health indicators | World Bank World Development Indicators | various | 2010–2020 |

## Key variables in `master_dataset.csv`

The key is `iso3` (uppercase ISO 3166-1 alpha-3; Kosovo = `XKX`) + `year`.

| Group | Variables |
|---|---|
| Outcomes | `preterm_pct` (+ `_lower`, `_upper`), `stillbirth_per1000` |
| Outcome quality flags | `preterm_modelled` (1 = no national input data), `has_both_outcomes` |
| Climate | `temp_anomaly`, `temp_anomaly_5yr`, `vulnerability`, `readiness` |
| Development and healthcare | `gdp_per_capita`, `uhc_index`, `skilled_birth_attendants`, `health_expenditure`, `sanitation_access`, `female_education` |
| Demographic | `live_births`, `population`, `fertility_rate`, `urbanization_pct`, `life_expectancy`, `pop_density`, `physio_density`, `region` |
| Log transforms | `log_gdp_per_capita`, `log_health_expenditure`, `log_population`, `log_pop_density`, `log_physio_density` |

## Methods

- **Cleaning:** country codes standardized to ISO3, years restricted to 2010–2020, aggregate regions removed, and checks for duplicate country-years, ranges and uncertainty bounds. Missing values are left as missing in the cleaned files.
- **Statistical analysis:** country-year panel regression with year fixed effects and standard errors clustered by country. Predictors are z-scored. Model 1 uses climate variables only and Model 2 adds `log_gdp_per_capita` and `uhc_index`. Multicollinearity was checked with VIF (all < 5).
- **Sensitivity checks:** country means (one observation per country), log-transformed outcomes, weighting by live births, and measured-only preterm data.
- **Machine learning:** linear regression, decision tree and random forest with 5-fold cross-validation grouped by country (so no country appears in both the training and test sets). Feature sets compared: climate only, socioeconomic only, and combined. Also high-risk classification (top quartile) and 2030 scenarios.

## Key findings

1. **Trends:** births-weighted stillbirth rates fell from 17.3 to 14.6 per 1,000 between 2010 and 2020. Preterm rates stayed around 10%.
2. **Climate vulnerability and preterm birth:** a 1 SD increase in vulnerability is associated with +0.55 percentage points of preterm births (about 7%) after adjusting for GDP and health coverage. The result held in all 5 model versions.
3. **Climate vulnerability and stillbirth:** strongly associated with stillbirth, but the association shrinks by 84% after adjustment and is only borderline significant (p = 0.046). Development and healthcare access explain most of the gap.
4. **Temperature anomaly:** no evidence that warming increases either outcome at country level. The small negative association reflects geography (wealthy high-latitude countries have warmed fastest), not a protective effect.
5. **Machine learning:** stillbirth is highly predictable from socioeconomic indicators (grouped cross-validation R² ≈ 0.85), with UHC the most important feature. Preterm birth is essentially unpredictable from country-level indicators (R² ≈ 0).

## Limitations

- **Ecological design:** these are country-level associations. They don't show causation and can't be applied to individual pregnancies.
- **Temperature anomaly measures warming relative to each country's own baseline**, not absolute heat exposure or heatwaves during pregnancy.
- **The ND-GAIN vulnerability score includes health and economic components**, so it partly overlaps with the socioeconomic controls.
- **47% of preterm country-years are modelled** without national input data.
- **19 countries drop out of the regression sample because of missing data**, including several conflict-affected and highly vulnerable countries (e.g., Yemen, South Sudan, Venezuela).
- **2030 predictions are illustrative scenarios**, not forecasts. They use models trained on historical cross-country patterns.
- **Undergraduate students**, we are not a government agency or organisation with many resources in order to fully execute our project questions. We are limited by time, knowledge/expertise, and data availability. 

## How to run

1. Install the packages:
   ```bash
   pip install -r requirements.txt
   ```
2. Put the three reproductive-health raw files in `data/raw/`. The climate and socioeconomic notebooks download their own data.
3. Run the notebooks in the pipeline order above (in Jupyter, use **Kernel → Restart Kernel and Run All Cells**).

> **Note:** some notebooks still use absolute file paths (e.g. `/Users/.../data/merged_dataset.csv`). Change these to relative paths (e.g. `data/clean/merged_dataset.csv`) before running them on another machine.

### Required downloads before running

```
pandas
numpy
matplotlib
seaborn
scipy
statsmodels
scikit-learn
wbgapi
jupyter
```
