# ClimateHer — Climate & Reproductive Health Dashboard

Data Analytics and Machine Learning Project | 2010–2020

## About the project

We wanted to understand how climate conditions relate to pregnancy outcomes across countries, and whether those associations persist after accounting for differences in healthcare coverage and economic conditions. Our study focuses on two outcomes: preterm births and stillbirths.

We brought together reproductive health estimates, temperature anomalies, climate vulnerability and adaptation readiness indices, and socioeconomic indicators. The final dataset covers 200 countries and areas over 11 years, with 2,200 country-year records. Not every indicator is available for every record.

The project combines exploratory data analysis, statistical regression and machine learning with an interactive Streamlit dashboard. The dashboard is intended for public health professionals, researchers and anyone interested in the topic. It can be used without opening the notebooks or having a background in statistics or programming.

## Research questions

- Where are higher reproductive health burdens concentrated, and how have they changed over time?
- How are climate conditions associated with preterm birth and stillbirth rates?
- Do these associations persist after accounting for economic conditions and healthcare coverage?
- How well do climate and socioeconomic indicators predict pregnancy outcomes in countries held out of model training?
- Where do relatively high warming, adverse pregnancy outcomes and limited adaptation readiness overlap?

## Live Dashboard

ClimateHer is hosted on Streamlit Community Cloud and is freely accessible through a web browser.

**Access the dashboard:** [ClimateHer](https://climateher-ixvd7th2dhdqkrlbqf.streamlit.app)

The online version allows users to explore our findings, interact with maps and charts, compare countries, apply filters and download selected data without installing any software.

If the application has gone to sleep due to inactivity, follow the on-screen instructions to wake it up.

The installation instructions below are intended for users who wish to run the application locally or reproduce our work independently.

## Getting started

You will need Python 3, pip and a copy of the repository. The dashboard uses Streamlit, pandas, NumPy, Plotly and SciPy; the project requirements also include statsmodels and scikit-learn for the statistical and machine learning work.

Clone the repository and enter its directory, or open the downloaded project folder in a terminal:

```bash
git clone https://github.com/taliandberlioz/Data-Analytics-and-Machine-Learning-Project.git
cd Data-Analytics-and-Machine-Learning-Project
```

Use a branch or release that contains the dashboard files listed below. If you already have the repository open in GitHub Codespaces, skip the clone step.

From the repository root, enter the dashboard folder, then create a virtual environment and install the project dependencies:

```bash
cd dashboard
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

On Windows PowerShell, activate the environment with `.\.venv\Scripts\Activate.ps1` instead. If your system uses `python3` rather than `python`, use that command when creating the environment.

Start the dashboard from the `dashboard/` directory:

```bash
python -m streamlit run app.py
```

Open the local address printed in the terminal (normally `http://localhost:8501`). For GitHub Codespaces, use:

```bash
python -m streamlit run app.py --server.address=0.0.0.0
```

Open the forwarded address for port 8501 using the **Ports** panel. To stop the application, press `Ctrl+C` in the terminal.

Keep the five required CSV files in their existing project folders (see the repository structure below). No API key or model training is required to run the dashboard. Keep `dashboard/.streamlit/config.toml` in its original location to retain the custom light theme.

## Using the dashboard

| Section | What you can do |
| --- | --- |
| Start Here | Read about the study, choose a section and learn what the indicators mean. |
| Global Explorer | Explore eight indicators on a world map; filter by year, region, GDP and healthcare coverage. Download the filtered map data. |
| Country Explorer | Search for a country, view its location and indicator values, and explore its historical trends. |
| Relationship Explorer | Choose two indicators, examine a scatter plot and review the correlation and linear trend. |
| Country Comparison | Compare two countries in the same year and follow their historical trends side by side. |
| Priority Countries | Identify overlaps between higher warming and higher health burden, and filter for countries with lower adaptation readiness. |
| Research Findings | Explore the main conclusions, adjusted regression results, model performance, feature importance and limitations. |

For a walkthrough of the controls, graph interpretation and methodology, see the [Dashboard Guide](DASHBOARD_GUIDE.md).

## Data sources

| Domain | Source used in the project |
| --- | --- |
| Preterm birth estimates | WHO / UNICEF |
| Stillbirth estimates | UNICEF / UN Inter-agency Group for Child Mortality Estimation (UN IGME) |
| Live birth counts | UN World Population Prospects 2024, via Our World in Data |
| Land temperature anomalies | FAOSTAT, via KAPSARC |
| Climate vulnerability and readiness | Notre Dame Global Adaptation Initiative (ND-GAIN) |
| Socioeconomic and healthcare indicators | World Bank World Development Indicators / WHO |

Datasets were aligned using three-letter country codes (ISO3) and calendar years. The original cleaning notebooks and `data_dictionary.csv` provide additional context on the variables and their preparation.

## Analysis and main findings

The exploratory analysis uses maps, country comparisons, correlations and annual median-based climate-health screening. The statistical analysis uses ordinary least squares regression with standardized predictors, year fixed effects and country-clustered standard errors. The main regression sample contains 1,977 complete-case observations from 181 countries and areas.

Climate vulnerability remained positively associated with preterm birth rates after adjusting for GDP and healthcare coverage. The adjusted coefficient was about 0.548 percentage points per standard deviation of vulnerability (p = 0.008). The stillbirth association became much smaller after adjustment. Temperature anomaly and climate vulnerability measure different things: the latter is a composite index that also incorporates structural and health conditions.

The machine learning analysis compares linear regression, decision trees and random forests using climate-only, socioeconomic-only and combined predictor sets. Five-fold cross-validation groups observations by country so that countries in a test fold are not in its training fold. The best stillbirth regression used socioeconomic indicators alone (mean cross-validated R² = 0.850); adding climate variables did not improve that linear model. Preterm birth regression performance was near zero or negative across the reported evaluations, indicating limited predictive value for held-out countries.

The priority screening identifies countries with relatively high five-year warming and health burden alongside below-median adaptation readiness. These flags are intended to guide further investigation, not to establish causal effects or recommend specific interventions.

## Repository structure

The following files make up the dashboard and its supporting documentation:

```text
dashboard/
    app.py
    requirements.txt
    README.md
    DASHBOARD_GUIDE.md
    .gitignore
    .streamlit/config.toml
data/
    master_dataset.csv
    raw data/
        climate.csv
        climate_health_priority.csv
    reproductive_clean/
        repro_health_clean.csv
notebooks/
    machine learning/
        INITIAL_model_performance_results.csv
README.md (main project documentation)
```

The theme file is required for the intended appearance, but not for the analytical calculations. The README and guide are documentation rather than runtime dependencies.

The original analysis and data preparation files are also included in the project:

| File | Purpose |
| --- | --- |
| `Reproductive_Health_Cleaning.ipynb` | Prepare reproductive health and birth count data. |
| `climate_cleaning.ipynb` | Prepare climate indicators. |
| `socioeconomic_data_cleaning.ipynb` | Retrieve and clean socioeconomic indicators. |
| `creating_master.ipynb` | Merge the cleaned datasets and prepare additional variables. |
| `climate_health_eda.ipynb` | Explore geographical patterns and produce the priority classifications. |
| `Reproductive_Health_Analysis-4.ipynb` | Descriptive analysis, regressions and sensitivity checks. |
| `initial ML regressions.ipynb` | Model evaluation, feature importance and classification analysis. |
| `continued ML regressions.ipynb` | Further machine learning and classification analysis. |
| `predictions.ipynb` | Separate exploratory prediction work; not used as a live forecasting feature in the dashboard. |
| `data_dictionary.csv` | Variable definitions for the reproductive health data and identifiers. |
| `preterm_rates.csv`, `stillbirth_rate.csv`, `birth_count.csv`, `births_clean.csv`, `raw_socioeconomics.csv`, `socioeconomic.csv` | Source and intermediate datasets. |

`DONOTUSEsocioeconomic.csv` is not used by the dashboard; use `socioeconomic.csv` for the cleaned socioeconomic data.

## Reproducibility and limitations

The dashboard reads the supplied cleaned data and saved model evaluations. Regression coefficients, sensitivity results and feature importance values are taken from saved notebook outputs at their reported precision. Opening Research Findings does not refit models; its results cover the full study period and are independent of exploratory page filters.

To rerun the notebooks, use a Jupyter environment with the project libraries and any additional notebook dependencies (including matplotlib, seaborn and wbgapi). Some original notebooks use absolute local paths or refer to `data/merged_dataset.csv` rather than the repository's `data/master_dataset.csv`; update the relevant input and output paths for your environment before execution. Source-retrieval steps may require internet access. The supplied CSVs allow the dashboard to run without repeating the cleaning or training steps.

This is a country-level observational study. National averages cannot capture individual exposure, local heat extremes or individual pregnancy risk. The vulnerability index includes factors related to health and development, some socioeconomic values were filled during preprocessing, and a substantial share of preterm birth estimates are model-based without national input data. Missing observations and uneven data coverage may affect the results. The models have not been validated for clinical use or future-year forecasting.

The dashboard is a research and exploratory tool, not a medical decision system or an official country priority list.
