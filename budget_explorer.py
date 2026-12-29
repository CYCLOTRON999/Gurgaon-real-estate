import json
from pathlib import Path

import plotly.express as px
import streamlit as st

from area_price import load_listings, sector_options
from price_charts import money


def find_matches(df, budget, kind, rooms, area):
    homes = df[df["built_up_area"] >= area]
    if kind != "All":
        homes = homes[homes["property_type"] == kind.lower()]
    if rooms != "Any":
        homes = homes[homes["bedRoom"] == rooms]

    matches = homes[homes["price"] <= budget]
    extra = homes[(homes["price"] > budget) & (homes["price"] <= round(budget + 0.10, 2))]
    return matches, len(extra)


def sector_summary(matches):
    return matches.groupby("sector").agg(
        matches=("price", "size"),
        price=("price", "median"),
        area=("built_up_area", "median"),
        rate=("price_per_sqft", "median")
    ).sort_values("matches", ascending=False)


def budget_map(df, summary, mobile):
    with open(Path(__file__).parent / "dataset" / "sectors.geojson") as file:
        boundaries = json.load(file)

    # Keep localities with zero matches visible in grey.
    places = df.groupby("sector")[["latitude", "longitude"]].mean().join(summary).reset_index()
    places["matches"] = places["matches"].fillna(0).astype(int)
    places["id"] = places["sector"].str.lower()
    ids = [feature["id"] for feature in boundaries["features"]]
    sectors = places[places["id"].isin(ids)]
    dots = places[~places["id"].isin(ids)]
    maximum = max(1, places["matches"].max())
    scale = [[0, "#cbd3d2"], [0.5 / maximum, "#cbd3d2"],
             [0.6 / maximum, "#85d6ae"], [1, "#005338"]]

    fig = px.choropleth_map(
        sectors, geojson=boundaries, locations="id", color="matches",
        range_color=[0, maximum], color_continuous_scale=scale,
        custom_data=["sector", "matches"], opacity=0.85,
        center={"lat": 28.44, "lon": 77.01}, zoom=9.8 if mobile else 10.5,
        map_style="carto-positron"
    )
    fig.update_traces(marker_line_color="white", marker_line_width=1.2)
    points = px.scatter_map(dots, lat="latitude", lon="longitude", color="matches",
                            custom_data=["sector", "matches"])
    points.update_traces(marker_size=14)
    fig.add_trace(points.data[0])
    fig.update_traces(hovertemplate="<b>%{customdata[0]}</b><br>%{customdata[1]} matches<extra></extra>")
    fig.update_layout(height=380 if mobile else 440, margin=dict(l=0, r=0, t=0, b=0),
                      coloraxis_showscale=False)
    return fig


@st.fragment
def show_budget(mobile=False):
    df = load_listings()
    st.subheader("Budget Explorer", anchor=False)
    st.caption("Explore historical asking prices. These listings may no longer be available.")
    a, b, c, d = st.columns(4)
    budget = a.number_input("Maximum budget (₹ crore)", min_value=0.0, value=1.50, step=0.1)
    kind = b.segmented_control("Property type", ["All", "Flat", "House"], default="Flat",
                               required=True, width="stretch", key="budget_type")
    rooms = c.selectbox("Bedrooms", ["Any"] + list(range(1, 11)), index=3)
    area = d.number_input("Minimum area (sq ft)", min_value=0, value=1200, step=100)

    matches, extra = find_matches(df, budget, kind, rooms, area)
    summary = sector_summary(matches)
    if matches.empty:
        st.info(f"No matches. An extra ₹10 lakh would add {extra} listings. "
                "Try lowering the minimum area or choosing Any for bedrooms.")
        return

    st.html(f"""
        <div class="listing-summary" aria-live="polite">
          <div>Matching listings<strong>{len(matches):,}</strong></div>
          <div>Localities<strong>{len(summary)}</strong></div>
          <div>Median price<strong>{money(matches.price.median())}</strong></div>
          <div>Median area<strong>{matches.built_up_area.median():,.0f} sq ft</strong></div>
        </div>
    """)
    st.markdown(f"Raising your budget to **{money(budget + 0.10)}** (+₹10 lakh) would add "
                f"**{extra:,} listings** with the same requirements.")
    st.plotly_chart(budget_map(df, summary, mobile), theme=None, width="stretch",
                    config={"displaylogo": False})
    st.caption("Darker green means more matches. Grey means zero matches. Dots mark localities "
               "without clear boundaries. Hover or tap for counts. "
               "[GMDA boundaries](https://onemapdepts.gmda.gov.in/server/rest/services/onemap/Boundary_GMDA/MapServer/67)")

    st.subheader("Compare localities", anchor=False)
    reliable = summary[summary["matches"] >= 5]
    if not reliable.empty:
        cheapest = reliable.price.idxmin()
        largest = reliable.area.idxmax()
        st.markdown(f"Among localities with at least five matches, **{cheapest}** has the lowest "
                    f"median price ({money(reliable.price.min())}) and **{largest}** has the most "
                    f"space by median area ({reliable.area.max():,.0f} sq ft).")
    else:
        st.caption("Each locality has fewer than five matches. Treat these comparisons with care.")
    order = st.segmented_control("Rank by", ["Most matches", "Lowest price", "Most space"],
                                 default="Most matches", required=True)
    if order == "Lowest price":
        summary = summary.sort_values("price")
    elif order == "Most space":
        summary = summary.sort_values("area", ascending=False)

    table = summary.reset_index()
    table.columns = ["Locality", "Matches", "Median ₹ Cr", "Median sq ft", "Median ₹/sq ft"]
    st.caption("Select a row to see its listings below. Clear the selection to see all matches.")
    selection = st.dataframe(table, hide_index=True, width="stretch", height=250,
                             on_select="rerun", selection_mode="single-row",
                             key=f"results-{budget}-{kind}-{rooms}-{area}-{order}")
    rows = selection.selection.rows
    locality = "All localities"
    if rows:
        locality = table.iloc[rows[0]]["Locality"]
        matches = matches[matches["sector"] == locality]

    st.subheader(f"{locality} · {len(matches):,} listings", anchor=False)
    listings = matches.sort_values("price")[["sector", "society", "property_type", "bedRoom",
                                           "price", "built_up_area", "bathroom", "agePossession"]]
    listings.columns = ["Locality", "Society", "Type", "Bedrooms", "Price (₹ Cr)",
                        "Area (sq ft)", "Bathrooms", "Property age"]
    st.dataframe(listings, hide_index=True, width="stretch", height=310)
