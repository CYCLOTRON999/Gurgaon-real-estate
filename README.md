# Nestwise · Gurgaon real estate

[![Launch live app](https://img.shields.io/badge/Streamlit-Launch_live_app-11634e?style=for-the-badge&logo=streamlit&logoColor=white)](https://nestwise-gurgaon.streamlit.app/)

![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?logo=streamlit&logoColor=white)
![scikit-learn](https://img.shields.io/badge/scikit--learn-28667A?logo=scikitlearn&logoColor=white)
![XGBoost](https://img.shields.io/badge/XGBoost-135F4B)
![Plotly](https://img.shields.io/badge/Plotly-26294F?logo=plotly&logoColor=white)
![Statsmodels](https://img.shields.io/badge/Statsmodels-486782)

**Where in Gurgaon could ₹1.5 crore buy a 3 BHK with at least 1,200 sq ft?** Nestwise finds 528 historical flat listings across 56 localities that met those criteria. Raising the budget by ₹10 lakh brings 71 more listings into view.

Nestwise combines a price estimator, interactive maps and statistical analysis to explore **3,329 historical asking prices across 101 localities**. The data describe advertised prices. They do not establish current availability or completed sale prices.

[Run locally](#run-locally) · [Explore the app](#explore-the-app) · [Model results](#model-results) · [Architecture](#architecture) · [Reproduce the analysis](#reproduce-the-analysis)

![Nestwise home page with Gurgaon market overview](docs/home.png)

## Explore the app

| Page | What you can do |
| --- | --- |
| **Home** | See citywide figures and compare the four localities with the most listings. |
| **Price estimator** | Enter ten property details to estimate an asking price, inspect a historical error range and save examples in your browser. |
| **Market insights** | Compare median asking prices and rates per square foot. Select a locality to open it in the estimator. |
| **Analytics → Overview** | Explore the sector map, area versus price, bedroom mix, price box plots and flat versus house distributions. |
| **Analytics → Budget Explorer** | Filter by budget, property type, bedrooms and minimum area. Rank localities by matches, price or space and select a row to inspect the listings. |
| **Price drivers** | Compare a change in bedroom count at fixed area with a typical upgrade that also changes area and bathrooms. |

### From a budget to a shortlist

![Budget Explorer with matching localities and the effect of increasing the budget](docs/budget.png)

The green map shows where matching listings occur. The affordability and space highlights require at least five matches per locality. The full table includes smaller groups so you can inspect the evidence yourself.

<details>
<summary>View the estimator, market comparison and analytics map</summary>

![Property form and estimated asking price](docs/estimator.png)

![Locality comparison in Market insights](docs/market.png)

![Sector map coloured by average asking price per square foot](docs/analytics.png)

</details>

### What the listings tell us

- **Bedroom count and floor area tell different stories.** For flats, the fitted difference for one extra bedroom was +₹43.47 lakh before accounting for area. With area included, it was −₹0.56 lakh. The 95% interval spans −₹10.68 lakh to +₹9.56 lakh, so the data give no clear direction for a bedroom alone.
- **A typical upgrade also adds space.** In the flat analysis, median area rises from 1,180 sq ft for a 2 BHK to 1,700 sq ft for a 3 BHK. Including the changes in area and bathrooms gives a modelled difference of +₹61.68 lakh. This is an illustrative comparison between homes, not a renovation return.
- **The property mix matters.** Across the original listings, the median asking price was ₹1.42 crore for flats and ₹4.25 crore for houses. These groups differ in size and location, so the gap alone cannot isolate the effect of property type.

![Price drivers comparing fixed area and typical home upgrades](docs/drivers.png)

## Model results

The [training notebook](ml.ipynb) compares regressors and uses Hyperopt to tune XGBoost. The final comparison evaluates two input sets using the same five cross-validation folds. Listings from one society stay in the same fold. Independent homes are grouped by sector.

| XGBoost configuration | Mean R² on log1p(price) ↑ | Mean absolute error ↓ | Median absolute error ↓ |
| --- | ---: | ---: | ---: |
| 12 inputs | 0.84534 | ₹65.88 lakh | ₹29.89 lakh |
| **10 inputs · used in Nestwise** | **0.84643** | **₹64.96 lakh** | **₹29.12 lakh** |

[Saved validation results](models/validation.csv) · Errors are measured on the original price scale. The ten-input model performed similarly and lets users skip the luxury score and furnishing codes.

Mean errors were larger for houses (₹1.42 crore) than flats (₹43.48 lakh). Earlier tuning used this dataset, and the evaluation covers unseen groups within it. Performance on future sales remains unknown.

## Architecture

```mermaid
flowchart TD
    A["3,329 historical listings"] --> B["ml.ipynb · 3,325 unique rows"]
    B --> C["Preprocessing and tuned XGBoost"]
    C --> D["Saved pipeline and input options"]
    D --> E["predict.py"]
    B --> F["model_data.csv"]
    A --> G["insights.ipynb · 3,271 screened rows"]
    G --> H["Flat and house OLS coefficients"]
    A --> I["Plotly analytics and Budget Explorer"]
    J["GMDA sector boundaries"] --> I
    E --> K["Streamlit · app.py"]
    F --> K
    H --> K
    I --> K
    L["Custom interface · ui/"] --> K
```

## Run locally

The repository includes the fitted models. You can run the app without training them. The exported pipeline was tested with Python 3.15.3. On macOS or Linux, run the following commands.

```sh
git clone https://github.com/CYCLOTRON999/Gurgaon-real-estate.git
cd Gurgaon-real-estate
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m streamlit run app.py --server.address 127.0.0.1
```

Open [localhost:8501](http://localhost:8501/) while Streamlit is running. Keep [.streamlit/config.toml](.streamlit/config.toml) so the app can serve the local artwork. The CARTO basemap needs internet access.

## Reproduce the analysis

Install the training dependencies and use this environment as your Jupyter kernel.

```sh
.venv/bin/python -m pip install -r requirements-training.txt jupyterlab
.venv/bin/python -m jupyterlab
```

| Workflow | Inputs and outputs |
| --- | --- |
| [Prediction notebook](ml.ipynb) | Removes four duplicates, fits the pipeline and exports the model, input options, [model data](dataset/model_data.csv) and validation scores. The ordinal [feature selection table](dataset/selected_features.csv) belongs to an earlier experiment. |
| [Inference notebook](insights.ipynb) | Excludes 54 additional listings below 200 sq ft due to possible unit errors. Fits separate OLS models for 2,580 flats and 691 houses. Exports [flat](models/insights_flat.csv) and [house](models/insights_house.csv) coefficients. |
| [Analytics](area_price.py) | Uses all rows in [data_viz1.csv](dataset/data_viz1.csv) for the [map](geo_map.py), [BHK breakdown](bhk_chart.py), [price comparisons](price_charts.py) and [budget search](budget_explorer.py). |

The inference notebook checks correlation, variance inflation and residuals. Confidence intervals allow for clustering within societies, grouping independent houses by sector. The [Price drivers page](insights.py) uses citywide coefficients for each property type. Its locality selector changes the example medians and requires ten listings in each bedroom group. The area cutoff may exclude genuine small homes.

The [map data](dataset/sectors.geojson) contain 97 [GMDA sector outlines](https://onemapdepts.gmda.gov.in/server/rest/services/onemap/Boundary_GMDA/MapServer/67). Sector 1 uses Manesar M1 based on coordinates and society names. Gwal Pahari, Manesar, Sector 8 and Sector 9 appear as approximate points because their boundary matches were unclear.

## Estimate ranges

[estimate_ranges.py](estimate_ranges.py) calculates the 10th and 90th percentiles of actual listing price divided by out-of-fold prediction, separately for flats and houses. The app multiplies a prediction by these two ratios. This gives historical context for the model's error. Coverage for new homes is unknown. After retraining, run `.venv/bin/python estimate_ranges.py` to refresh `models/ranges.json` and restart Streamlit.

## Example prediction

The tuned XGBoost pipeline estimates listing prices in **₹ crore**. Run the example from the project directory with `.venv/bin/python predict.py`. The sample flat in Sector 69 returns approximately ₹1.40 crore.

## Using the model in an app

Keep [predict.py](predict.py), the [pipeline](models/pipeline.pkl) and [input options](models/input_options.pkl) together in their current folders. Use the versions in [requirements.txt](requirements.txt). The export was tested on Python 3.15.3.

Import `input_options` and `predict_price` from `predict`. Use the option lists to build the form, then pass one dictionary to `predict_price`. The example at the bottom of [predict.py](predict.py) shows the exact names and types. The function raises `ValueError` for unsupported inputs.

- Use a listed location for `sector`. The model covers 101 locations.
- Enter `built_up_area` in square feet and bedrooms and bathrooms as counts. The saved area limits are the observed extremes. Some source areas appear unusually small and may have inconsistent units.
- Keep `balcony` as text, including `"3+"`. Use 0 or 1 for each room flag.
- Map floors 0–3 to `low rise`, 4–8 to `mid rise` and 9 or above to `high rise`.
- The pipeline encodes the inputs and reverses the log transformation automatically. To display lakh, multiply the returned crore value by 100.
