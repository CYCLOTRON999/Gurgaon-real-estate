"""Gurgaon price map. Run this file directly to preview it with Plotly."""
import json
from pathlib import Path

import pandas as pd
import plotly.express as px


def create_map(mobile=False):
    folder = Path(__file__).parent / "dataset"
    df = pd.read_csv(folder / "data_viz1.csv")

    # Calculate the average values for each sector.
    columns = ["price", "price_per_sqft", "built_up_area", "latitude", "longitude"]
    group_df = df.groupby("sector")[columns].mean().reset_index()
    group_df["listings"] = df.groupby("sector").size().values
    group_df["locality"] = group_df["sector"].str.title()

    # The GeoJSON file contains the outlines of 97 sectors.
    with open(folder / "sectors.geojson") as file:
        boundaries = json.load(file)

    sectors = [feature["id"] for feature in boundaries["features"]]
    sector_df = group_df[group_df["sector"].isin(sectors)]
    point_df = group_df[~group_df["sector"].isin(sectors)]

    colors = ["#ffe49b", "#a8d593", "#48b893", "#117c73", "#13465d", "#152749"]
    details = ["locality", "price_per_sqft", "price", "built_up_area", "listings"]

    fig = px.choropleth_map(
        sector_df, geojson=boundaries, locations="sector",
        color="price_per_sqft", color_continuous_scale=colors,
        range_color=[group_df["price_per_sqft"].min(), group_df["price_per_sqft"].max()],
        custom_data=details, opacity=0.82,
        center={"lat": 28.44, "lon": 77.01},
        zoom=9.8 if mobile else 10.5, map_style="carto-positron"
    )
    fig.update_traces(marker_line_color="white", marker_line_width=1.3)

    # Use the CSV coordinates where a matching boundary is unavailable.
    points = px.scatter_map(
        point_df, lat="latitude", lon="longitude",
        color="price_per_sqft", size="built_up_area", size_max=18,
        custom_data=details
    )
    fig.add_trace(points.data[0])

    fig.update_traces(hovertemplate=(
        "<b>%{customdata[0]}</b><br>"
        "Avg. rate ₹%{customdata[1]:,.0f} / sq ft<br>"
        "Avg. price ₹%{customdata[2]:.2f} Cr<br>"
        "Avg. area %{customdata[3]:,.0f} sq ft<br>"
        "%{customdata[4]} listings<extra></extra>"
    ))
    fig.update_layout(
        height=460 if mobile else 540,
        margin=dict(l=0, r=0, t=0, b=64),
        coloraxis_colorbar=dict(
            orientation="h", x=0.5, xanchor="center", y=-0.02, yanchor="top",
            title="", thickness=10, len=0.95 if mobile else 0.6,
            tickprefix="₹", tickformat=",.0f", nticks=5 if mobile else 8
        )
    )
    return fig


if __name__ == "__main__":
    fig = create_map()
    fig.show()
