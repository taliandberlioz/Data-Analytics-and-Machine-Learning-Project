# Dashboard Guide

ClimateHer — Climate & Reproductive Health Dashboard | Study period: 2010–2020

This guide explains how to explore the dashboard and interpret its results. The application brings together country-level reproductive health, climate and socioeconomic data so that users can investigate patterns without needing to read the analysis notebooks.

For installation and repository details, see [README.md](README.md).

## Accessing ClimateHer

ClimateHer is hosted on Streamlit Community Cloud and can be accessed directly through a web browser.

**Open the dashboard:** [ClimateHer](https://climateher-ixvd7th2dhdqkrlbqf.streamlit.app)

No software installation or programming experience is required. Users can explore all seven dashboard sections, interact with maps and charts, compare countries, apply filters and download selected data.

We recommend starting with the Start Here page, which introduces our study and explains the main indicators.

If the application has gone to sleep due to inactivity, follow the on-screen instructions to wake it up.

For users who wish to run the dashboard independently, installation instructions are available in the [README](README.md).

## 1. Find your way around

The dashboard opens on **Start Here** for a new session. Use the navigation in the sidebar or the buttons on the introductory page to move between sections. Every analytical page includes an explanation of its purpose, a suggested example and definitions of its indicators. Expand the explanatory sections for additional context.

The controls in the sidebar depend on the selected page. For example, changing the year on Global Explorer does not change the full-study regression results on Research Findings. Use the reset button on pages where one is provided to return to the default selections.

Most charts are interactive: hover over a country, point, bar or line to inspect its values. Tables can be scrolled to see more observations. CSV downloads are available in several sections and contain the data for the relevant selection or analysis.

## 2. Explore the data

### Start Here — What is this study?

Read the project introduction and use the glossary to become familiar with the indicators. The coverage figures describe the master dataset: 200 countries and areas, 2,200 country-year records and 11 study years. They do not imply that every country has a reported value for every variable.

### Global Explorer — World maps

Choose a year and one of the eight indicators. Narrow the selection by geographical region, GDP per capita or healthcare coverage if needed. The two counts distinguish all countries matching the filters from those with a value for the selected indicator.

The map color corresponds to the indicator value, not a risk ranking. Use the legend to interpret the scale. Each indicator has its own fixed color range across years and filters, which makes maps for the same indicator comparable. Gray indicates excluded countries, purple-gray indicates unavailable indicator values, and pale land may represent countries outside the dataset or unmapped areas. Small territories may not have visible map geometry.

Open the country profile selector beneath the map to explore one country in more detail. The underlying data table and **Download displayed map data (CSV)** button use the current map filters. The export includes country, ISO3 code, region, year, the selected indicator and its availability status; missing values are left blank.

Try this: choose stillbirth rate and compare the world map in 2010 and 2020. Look for changes in geographical patterns rather than assuming that any change is caused by climate.

### Country Explorer — One country

Search for a country and select a profile year. The locator map highlights the selected country in teal; its color does not represent a health or climate value. Toggle the zoom to switch between a close view and world context.

The profile contains reproductive health, climate and socioeconomic indicators. Each metric has its own unit, and unavailable values are shown as N/A. A note appears for preterm estimates flagged as model-based without national input data.

The historical chart allows you to follow one indicator from 2010 to 2020. The dotted vertical reference line indicates the selected profile year. The historical data can also be viewed and downloaded.

Try this: select Bangladesh in 2020 and inspect the preterm birth rate, adaptation readiness and healthcare coverage.

### Relationship Explorer — Compare indicators

Choose an indicator for the horizontal axis (X) and a different indicator for the vertical axis (Y). Select a year and optionally restrict the region, GDP or healthcare coverage. Each plotted point represents one country or area with both values available in the selected year.

You can color the points by region and show or hide the overall linear trendline. Hover over a point to identify its country. The count of paired observations shows how much data is being used; countries missing either selected indicator are excluded from the calculation.

- **Pearson correlation (r):** ranges from −1 to +1. Positive values indicate that higher values tend to occur together; negative values indicate that one tends to be lower when the other is higher. Values close to zero indicate little linear association, but do not rule out nonlinear relationships.
- **Linear fit (R²):** the share of variation in the plotted outcome described by the fitted straight line. For this simple regression with an intercept, R² equals r squared. It is not a held-out model evaluation.

The displayed interpretation updates with the selection. These are unweighted, unadjusted comparisons across countries in one year. Filtering by GDP or healthcare coverage does not replace a multiple regression that adjusts for these factors. Correlation does not establish causation.

Try this: select climate vulnerability on X and preterm birth rate on Y. For 2020 with unrestricted filters, the expected result is r ≈ +0.385 across 190 countries and areas. The displayed data can be exported from the underlying data section.

### Country Comparison — Two countries

Select two different countries and a common year. The locator maps and side-by-side table help compare the eight indicators using their original units. Choose a historical indicator to compare both countries over the full study period. The dotted reference line marks the selected comparison year.

The historical summary reports the 2010 and 2020 values and their difference in the original units, where both endpoints exist. For preterm birth, the change is in percentage points, not a relative percentage change. Gaps in the chart represent unavailable values in the supplied dataset; the chart does not fill those gaps itself. Some values in the dataset may already have been filled during preprocessing.

Try this: compare Bangladesh and Japan in 2020. Both have similar five-year temperature anomalies (about 1.09°C and 1.13°C), but their reproductive health outcomes differ substantially. Their preterm rates are about 16.16% and 5.57%, respectively. Differences in structural and healthcare conditions are worth exploring, but this comparison alone cannot explain why the countries differ.

### Priority Countries — Areas to investigate

A priority country in this study is a country or area where relatively high warming and adverse pregnancy outcomes coexist with relatively limited adaptation readiness. The purpose is to narrow down areas that may warrant closer public health and climate adaptation assessment.

For the selected year and health outcome, the original screening analysis uses annual median thresholds across available country observations. The median is the middle value of a sorted set of observations (or the average of the two middle values when the count is even).

The four map categories are defined by the five-year temperature anomaly and selected health outcome. Values at or above the relevant median count as higher; values below it count as lower.

| Map color | Category |
| --- | --- |
| Red | Higher warming / higher health burden |
| Gold | Higher warming / lower health burden |
| Blue | Lower warming / higher health burden |
| Teal | Lower warming / lower health burden |
| Purple | Insufficient classification data |

A screening flag requires all three conditions:

1. Five-year temperature anomaly at or above its annual median.
2. Preterm birth rate or stillbirth rate at or above its annual median, depending on the selected outcome.
3. Adaptation readiness below its annual median.

A red country is not automatically flagged: readiness is the additional condition. Missing data may leave the classification or screening status unknown. These are relative thresholds, not medical or policy cutoffs.

Select a year and outcome, then filter by region, category or screening status. Choose **Flagged** to isolate countries meeting all three conditions. Changing the filters does not recalculate the annual thresholds. The bar chart shows counts of countries in each displayed category, not the severity of their health burden. Use the table and CSV download to examine the country-level values.

As a check, the unrestricted 2020 preterm view contains 200 countries and areas, 186 classified and 22 flagged. The stillbirth view contains 200, 188 classified and 25 flagged. Both views report 17 unknown screening statuses. The priority analysis uses the original cleaned climate and health observations and may differ from other pages based on the master dataset.

A screening flag is not proof that warming caused poor pregnancy outcomes and is not an official designation or individual risk prediction. Unflagged countries may still have substantial health needs. Local evidence should be considered before any decision about resources or interventions.

## 3. Understand the Research Findings

This page presents fixed results for the full 2010–2020 study, rather than recomputing models when other page filters change. Its four tabs are designed to serve both general readers and users who want more technical details.

### Summary — Main conclusions

Start here for the main findings. The study distinguishes statistical association from prediction: a factor can be associated with an outcome after adjustment without providing strong predictions for unseen countries.

### Statistics — Adjusted associations

Choose either preterm birth or stillbirth. The grouped coefficient chart compares climate-only estimates with estimates adjusted for GDP and healthcare coverage. Both models include year fixed effects and use the same complete-case sample. Predictors are standardized, so coefficients represent the change in the outcome associated with a one-standard-deviation increase in a predictor. Units are percentage points for preterm birth and stillbirths per 1,000 total births for stillbirth.

The coefficient plot shows estimates and their 95% confidence intervals. The zero line provides a reference for the direction of the association. Intervals crossing zero do not meet the conventional two-sided 5% significance criterion. A p-value describes how incompatible the result is with a zero coefficient under the model assumptions; it is not the probability that the result is true or the size of an effect.

The statistical models use country-clustered standard errors to account for repeated observations within countries. Year fixed effects account for common differences between years. GDP and UHC adjustment does not remove all possible confounding. Sensitivity analysis examines alternative specifications, and variance inflation factors (VIF) help assess overlap between predictors. Coefficients from log-outcome models are not directly comparable in magnitude with level-outcome coefficients.

The adjusted vulnerability coefficient for preterm birth is approximately +0.548 percentage points (95% CI 0.141 to 0.955; p = 0.008). This association is not a measure of the causal effect of warming. The stillbirth vulnerability association is substantially attenuated after adjustment.

### Machine learning — Prediction quality

Choose a health outcome and performance metric to compare three algorithms (linear regression, decision tree and random forest) and three predictor sets (climate-only, socioeconomic-only and combined). The 18 regression evaluations use five-fold grouped cross-validation by ISO3, with entire countries held out of training in each test fold. Median imputation and applicable scaling take place within the model pipelines.

| Metric | Interpretation |
| --- | --- |
| Cross-validated R² | Higher is better. Negative values indicate performance worse than the test-fold mean reference used in the R² calculation. |
| RMSE | Root mean squared error, in outcome units; lower is better and large errors receive greater weight. |
| MAE | Mean absolute error, in outcome units; lower is better. |

For stillbirths, socioeconomic-only linear regression has mean R² = 0.8498, RMSE = 3.0739 and MAE = 2.2359 (errors in stillbirths per 1,000 total births). The best reported preterm regression has R² = 0.0031; this provides little predictive improvement over the reference.

The feature-importance chart uses the impurity-based importances from combined random forests fitted to the full sample. Larger percentages indicate greater contribution to the fitted model's splitting criterion, not causal effects or independent contributions. Correlated predictors and their scales can affect the ranking. The poor preterm regression performance limits the usefulness of its importance rankings.

The higher-burden classification analysis is different from the Priority Countries screen. It uses the upper quartile (75th percentile) of the outcome across the study to define a higher-burden class. Reported thresholds are 9.29% for preterm birth and 15.53 stillbirths per 1,000 total births. The random forest classifier's grouped cross-validation accuracy and F1 are 72.0% and 0.400 for preterm birth, and 93.5% and 0.874 for stillbirth. Accuracy is the share correctly classified; F1 balances precision and recall of the higher-burden class. Accuracy alone can be misleading when most observations belong to the lower-burden class. The example decision-tree rules are from a separate fitted tree, not the random forest that produced these accuracy scores.

### Methods — Data and limitations

This tab describes the study coverage, analytical methods, data sources and limits of interpretation. The master dataset covers 2,200 country-year records, while the main statistical models use 1,977 complete cases from 181 countries and areas. The ML evaluation tests generalization to held-out countries, not prediction of future years or individual patients.

## 4. Indicator reference

| Indicator | Unit | Meaning |
| --- | --- | --- |
| Preterm birth rate | % of live births | Live births before 37 completed weeks of pregnancy; higher means higher burden. |
| Stillbirth rate | per 1,000 total births | Stillbirths relative to all births; higher means higher burden. |
| Annual temperature anomaly | °C | Land temperature difference from the 1951–1980 reference average; positive values mean warmer than that reference. |
| Five-year temperature anomaly | °C | Average anomaly for the selected year and four preceding years, where available. |
| Climate vulnerability | 0–1 index | Composite exposure, sensitivity and adaptive capacity measure; higher means more vulnerable. |
| Adaptation readiness | 0–1 index | Capacity to mobilize investment and resources for climate adaptation; higher means stronger readiness. |
| GDP per capita (PPP) | Constant 2021 international dollars | Economic output per person adjusted for inflation and purchasing power, not individual income. |
| Healthcare coverage (UHC) | 0–100 service coverage index | Coverage of essential health services; higher means broader coverage, not the percentage of insured people. |

Additional model predictors include skilled birth attendance, sanitation access, female education, health expenditure, population density, physiological density (population per unit of arable land), urbanization, fertility rate and life expectancy. Selected economic and density predictors are log-transformed to reduce skew. The Machine Learning tab includes further predictor definitions.

## 5. Data quality and responsible interpretation

- The dataset contains national or area-level observations, not individual medical records. Country-level patterns cannot establish individual pregnancy risks or causal relationships.
- Some socioeconomic gaps were filled within countries using linear interpolation in both directions during data cleaning. These values are not necessarily directly observed in the corresponding year. This is separate from median imputation in the ML pipelines.
- The supplied master dataset contains 2,145 available preterm estimates, of which 1,012 are model-based without national input data. The dataset contains lower and upper uncertainty bounds, but the current dashboard mainly displays point estimates. Refer to `preterm_pct_lower` and `preterm_pct_upper` in the master dataset for the reported bounds.
- Missing indicator values are not zeros. With unrestricted GDP and UHC ranges, countries missing those indicators can still be included; applying narrower ranges excludes countries whose relevant filter values are missing.
- National land temperature anomalies are not measures of personal heat exposure. The ND-GAIN vulnerability index includes structural and health factors, and is not a physical temperature measure.
- Screening categories and model classification thresholds are study-specific. Neither the models nor the screening flags are clinical tools, and the study does not establish future predictive performance.

## 6. Troubleshooting

| Problem | What to check |
| --- | --- |
| The dashboard does not open | Activate the virtual environment, install the requirements and run the Streamlit command from the `dashboard/` directory. In Codespaces, open forwarded port 8501. |
| A dataset cannot be loaded | Check that the five required CSV files are in the project locations listed in the dashboard README and have their original filenames and column names. |
| The dashboard uses a different theme | Confirm `dashboard/.streamlit/config.toml` exists and run Streamlit from `dashboard/`; restart Streamlit and check its theme settings. |
| A map or chart has no observations | Broaden or reset filters, or choose another year or indicator. Some observations are unavailable. |
| A correlation is unavailable | Both indicators must have enough paired observations and variation. Choose different indicators or broaden the selection. |
| A country cannot be seen on a map | Use the country search or data table. Some small territories have no map geometry. |
| A CSV download is unavailable | Ensure the current selection contains data and look for the download button in the relevant data section. |

The dashboard is intended to support exploration and discussion. For formal analysis or policy decisions, refer to the original sources, notebooks and relevant local evidence.
