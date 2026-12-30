"""Display the regression results saved by insights.ipynb."""
from pathlib import Path

import pandas as pd
import streamlit as st

from area_price import load_listings, sector_options


def amount(value):
    return f"{value:+,.2f} lakh"


def explain_interval(row):
    st.caption(f"95% confidence interval in lakh rupees: {row.low:+.2f} to {row.high:+.2f}")
    if row.low <= 0 <= row.high:
        st.info("The interval includes zero. The data do not clearly show whether this feature is associated with a higher or lower price.")


def bedroom_comparison(df, results):
    left, right = st.columns(2)
    sector = left.selectbox("Location for the example", ["All Gurgaon"] + sector_options(df))
    start = right.selectbox("Bedroom upgrade", [1, 2, 3, 4, 5], index=1,
                            format_func=lambda n: f"{n} BHK → {n + 1} BHK")
    if sector != "All Gurgaon":
        df = df[df["sector"] == sector]

    before = df[df["bedRoom"] == start]
    after = df[df["bedRoom"] == start + 1]
    st.caption(f"{start} BHK · {len(before):,} listings   |   {start + 1} BHK · {len(after):,} listings")
    if min(len(before), len(after)) < 10:
        st.info("Choose another location or bedroom count. We need at least 10 listings in each group to compare typical homes.")
        return

    # Use the median size and bathroom count for each group.
    area = after.built_up_area.median() - before.built_up_area.median()
    baths = after.bathroom.median() - before.bathroom.median()
    bedroom = results.loc["bedRoom"]
    space = area / 100 * results.loc["area100", "lakh"]
    bathrooms = baths * results.loc["bathroom", "lakh"]
    total = bedroom.lakh + space + bathrooms

    left, right = st.columns(2)
    with left.container(border=True):
        st.markdown("**Same space, one more bedroom**")
        st.metric("Adjusted price difference", amount(bedroom.lakh))
        st.caption("Area, bathrooms and all other model inputs stay fixed.")
        explain_interval(bedroom)
    with right.container(border=True):
        st.markdown("**Typical change in home size**")
        st.metric("Combined price difference", amount(total))
        st.write(f"Median area changes from **{before.built_up_area.median():,.0f}** to "
                 f"**{after.built_up_area.median():,.0f} sq ft**. Median bathrooms change "
                 f"from **{before.bathroom.median():g}** to **{after.bathroom.median():g}**.")
        st.caption("This illustration changes three inputs together. Other model inputs stay fixed.")

    st.markdown("**How the changes add up**")
    parts = pd.DataFrame({
        "Feature": ["Bedrooms", "Built-up area", "Bathrooms"],
        "Change": ["+1", f"{area:+,.1f} sq ft", f"{baths:+g}"],
        "Price difference (₹ lakh)": [bedroom.lakh, space, bathrooms]
    })
    st.dataframe(parts, hide_index=True, width="stretch",
                 column_config={"Price difference (₹ lakh)": st.column_config.NumberColumn(format="%+.2f")})
    # Check how much the central 80% of recorded areas overlap.
    low = max(before.built_up_area.quantile(.1), after.built_up_area.quantile(.1))
    high = min(before.built_up_area.quantile(.9), after.built_up_area.quantile(.9))
    if low >= high:
        st.warning("Typical sizes barely overlap. The same-size comparison may describe a rare layout here.")
    else:
        st.caption(f"The central 80% of each group’s areas overlap from {low:,.0f} to {high:,.0f} sq ft. "
                   "This checks size only. Other features can still differ.")
    st.caption("Location changes the example medians. The regression slopes are citywide. "
               "The combined figure is a scenario, not the observed gap between listing prices.")


def feature_comparison(results):
    choices = {
        "Built-up area": "area100", "One extra bathroom": "bathroom",
        "Add a servant room": "servant room", "Add a store room": "store room",
        "Budget to semi-luxury": "luxury_Semi", "Budget to luxury": "luxury_Luxury",
        "Moderately old to new": "agePossession_New Property",
        "Moderately old to old": "agePossession_Old Property",
        "No balcony to one balcony": "balcony_1"
    }
    if "floor_High" in results.index:
        choices["Low to mid floor"] = "floor_Mid"
        choices["Low to high floor"] = "floor_High"

    feature = st.selectbox("Change to explore", list(choices))
    row = results.loc[choices[feature]].copy()
    if feature == "Built-up area":
        extra = st.slider("Additional area (sq ft)", 50, 1000, 100, step=50)
        row[["lakh", "low", "high"]] *= extra / 100

    st.metric("Estimated difference in asking price", amount(row.lakh))
    explain_interval(row)
    st.caption("This comparison holds the other inputs fixed. The model assumes a constant rate per extra 100 sq ft.")


@st.fragment
def show_insights():
    st.subheader("What changes the asking price?", anchor=False)
    kind = st.segmented_control("Property type", ["Flat", "House"], default="Flat",
                                required=True, key="insight_kind")
    df = load_listings().drop_duplicates()
    df = df[(df.property_type == kind.lower()) & (df.built_up_area >= 200)]
    path = Path(__file__).parent / "models" / f"insights_{kind.lower()}.csv"
    results = pd.read_csv(path, index_col=0)
    st.caption(f"Based on {len(df):,} historical {kind.lower()} listings. All differences are in ₹ lakh. "
               "These comparisons cannot predict the return on a renovation.")
    bedrooms, features = st.tabs(["Bedroom upgrade", "Other features"])
    with bedrooms:
        bedroom_comparison(df, results)
    with features:
        feature_comparison(results)
    with st.expander("How to read these results"):
        st.write("We fit separate linear regressions for flats and houses. Each coefficient describes "
                 "an average difference after adjusting for sector, area, bedrooms, bathrooms, balcony, "
                 "property age, extra rooms, luxury category and, for flats, floor category.")
        st.write("We removed exact duplicates and screened out areas below 200 sq ft because the units "
                 "look questionable. That may exclude genuine small homes. Intervals account for similar "
                 "listings in a society, grouping independent homes by sector. Unmeasured differences "
                 "such as build quality may still influence prices.")
        st.caption("Luxury score bands are up to 45, 46–94 and above 94. Floor bands are up to 3, 4–8 and 9 or higher.")
