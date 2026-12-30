# Nestwise · Gurgaon property price estimator

## Run the Streamlit app

Run these commands from the project directory on macOS or Linux. Skip the first command if you already have a virtual environment named `.venv`.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m streamlit run app.py --server.address 127.0.0.1
```

Open [Home](http://localhost:8501/) for a city overview and a comparison of the four localities with the most listings. Choose **Estimate my property** or open the second tab, [Price estimator](http://localhost:8501/#estimate). The first estimate uses an example flat in Sector 69. Edit the fields and choose **Update estimate** to recalculate. The bookmark saves a property in this browser's local storage. Use **Saved** to reopen or remove it.

[Market insights](http://localhost:8501/#market) compares historical asking prices and price per square foot by locality. Choose a row to use that locality in the estimator. Small samples, especially individual houses, can give unreliable comparisons.

[Analytics](http://localhost:8501/#analytics) maps the average `price_per_sqft` for each locality across all 3,329 rows in [data_viz1.csv](dataset/data_viz1.csv). Hover or tap to see average asking price, average built-up area and listing count. The estimator uses a separate table with four duplicates removed.

[geo_map.py](geo_map.py) uses 97 [GMDA sector outlines](https://onemapdepts.gmda.gov.in/server/rest/services/onemap/Boundary_GMDA/MapServer/67) stored in [sectors.geojson](dataset/sectors.geojson). Sector 1 uses Manesar M1 based on its coordinates and society names. Gwal Pahari, Manesar, Sector 8 and Sector 9 use dots at the approximate CSV coordinates because their boundaries were unclear. The CARTO basemap requires internet access.

Below the map, [Area vs Price](area_price.py) shows individual listings coloured by bedroom count. Select multiple localities or bedroom counts, choose a property type and adjust the price and area ranges. The chart and summary update together while the map stays citywide. **Show median lines** marks the median area and asking price of matching listings. **Reset** restores all listings.

The Streamlit entry point is [app.py](app.py). The form and charts are a Streamlit component in `ui/`. Keep `.streamlit/config.toml` with the project so Streamlit serves the local artwork in `static/`.

## Estimate ranges

[estimate_ranges.py](estimate_ranges.py) calculates the 10th and 90th percentiles of actual listing price divided by out-of-fold prediction, separately for flats and houses. The app multiplies a prediction by these two ratios. This gives historical context for the model's error. Coverage for new homes is unknown. After retraining, run `.venv/bin/python estimate_ranges.py` to refresh `models/ranges.json` and restart Streamlit.

## Model

The tuned XGBoost pipeline estimates listing prices in **₹ crore**. Run the example from the project directory with `.venv/bin/python predict.py`. The sample flat in Sector 69 returns approximately ₹1.40 crore.

## Using the model in an app

Keep [predict.py](predict.py), the [pipeline](models/pipeline.pkl) and [input options](models/input_options.pkl) together in their current folders. Use the versions in [requirements.txt](requirements.txt). The export was tested on Python 3.15.3.

Import `input_options` and `predict_price` from `predict`. Use the option lists to build the form, then pass one dictionary to `predict_price`. The example at the bottom of [predict.py](predict.py) shows the exact names and types. The function raises `ValueError` for unsupported inputs.

- Use a listed location for `sector`. The model covers 101 locations.
- Enter `built_up_area` in square feet and bedrooms and bathrooms as counts. The saved area limits are the observed extremes. Some source areas appear unusually small and may have inconsistent units.
- Keep `balcony` as text, including `"3+"`. Use 0 or 1 for each room flag.
- Map floors 0–3 to `low rise`, 4–8 to `mid rise` and 9 or above to `high rise`.
- The pipeline encodes the inputs and reverses the log transformation automatically. To display lakh, multiply the returned crore value by 100.

## Training and evaluation

Run [ml.ipynb](ml.ipynb) from the project directory using [requirements-training.txt](requirements-training.txt) in a Jupyter environment. The final section refits on 3,325 listings after removing four exact duplicates. It writes [model_data.csv](dataset/model_data.csv), both model files and [validation.csv](models/validation.csv). The earlier `selected_features.csv` is a separate ordinal encoding experiment. Only the final table matches the app inputs. Exclude `price` when predicting.

The final comparison uses five folds grouped by society. Independent homes are grouped by sector. The ten-input model avoids asking users to infer the luxury score or undocumented furnishing codes. Its mean log-price r2 was 0.84643. The mean absolute error was ₹64.96 lakh and the median absolute error was ₹29.12 lakh. Mean errors were larger for houses (₹1.42 crore) than flats (₹43.48 lakh).

These scores describe previously unseen groups in the same dataset. Earlier tuning used this dataset too. Treat estimates as exploratory, especially for houses and properties with unusual dimensions. There is no validation against later sale prices.

## Price drivers

Open [Price drivers](http://localhost:8501/#insights) to compare an extra bedroom at fixed area with an upgrade that also changes the median area and bathroom count. Each group needs at least 10 listings. Location changes the example medians. The coefficients come from separate citywide OLS fits for flats and houses. The Other features tab shows individual comparisons.

Install `requirements-training.txt` and run [insights.ipynb](insights.ipynb) from the project directory to refresh `models/insights_flat.csv` and `models/insights_house.csv`. The notebook removes duplicates and screens out areas below 200 sq ft, leaving 2,580 flats and 691 houses. The 95% intervals allow for clustering within societies and group independent homes by sector. These historical associations cannot establish the value of a renovation. The XGBoost pipeline runs separately.
