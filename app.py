"""Run with .venv/bin/streamlit run app.py from the project directory."""
import json
from pathlib import Path

import pandas as pd
import streamlit as st

from predict import input_options, predict_price
from geo_map import create_map
from insights import show_insights
from area_price import show_area_price
from bhk_chart import show_bhk
from budget_explorer import show_budget
from price_charts import show_box_plot, show_distribution

st.set_page_config(page_title="Nestwise · Gurgaon", page_icon="🏡", layout="wide")
root = Path(__file__).resolve().parent
ui = root / "ui"
ranges = json.loads((root / "models/ranges.json").read_text())

example = {
    "property_type": "flat", "sector": "sector 69", "built_up_area": 1600,
    "bedRoom": 3, "bathroom": 2, "balcony": "2", "agePossession": "Relatively New",
    "floor_category": "mid rise", "servant room": 0, "store room": 0,
}


def summary(rows):
    return {
        "size": len(rows),
        "price": float(rows["price"].median()),
        "rate": float(rows["rate"].median()),
    }


@st.cache_data
def market_data():
    listings = pd.read_csv(root / "dataset/model_data.csv")
    listings["rate"] = listings["price"] * 10_000_000 / listings["built_up_area"]

    # Only send locality summaries to the browser.
    markets = {}
    for kind in ["all", "flat", "house"]:
        rows = listings if kind == "all" else listings[listings["property_type"] == kind]
        groups = []
        for sector, properties in rows.groupby("sector"):
            groups.append({"sector": sector, **summary(properties)})
        markets[kind] = {"summary": summary(rows), "groups": groups}
    return markets


def estimate(details):
    price = predict_price(details)
    low, high = ranges[details["property_type"]]
    return {"details": details, "price": price, "low": price * low, "high": price * high}


def update_price():
    # Acknowledge every submission, including consecutive identical errors.
    st.session_state.response_id = st.session_state.get("response_id", 0) + 1
    try:
        details = st.session_state["nestwise"]["request"]
        st.session_state.result = estimate(details)
        st.session_state.error = None
    except (KeyError, TypeError, ValueError):
        st.session_state.error = "Check the property details and submit again."


if "result" not in st.session_state:
    st.session_state.result = estimate(example)

# Streamlit handles model calls and session state. The component handles the responsive form.
st.html("""<style>
[data-testid="stHeader"], [data-testid="stToolbar"], #MainMenu, footer {display:none}
[data-testid="stMainBlockContainer"] {max-width:none; padding:0; width:100%}
[data-testid="stMainBlockContainer"] > div {gap:0}
:is(.st-key-map_panel, .st-key-scatter_panel, .st-key-bhk_panel, .st-key-box_panel, .st-key-distribution_panel, .st-key-budget_panel) {width:min(1160px,90%); margin:24px auto 0;
  padding:18px 24px; background:white; border:1px solid #dfe6e1; border-radius:18px}
.st-key-distribution_panel, .st-key-budget_panel {margin-bottom:40px}
.st-key-analytics_tabs {width:min(1160px,90%); margin:20px auto 0}
.st-key-budget_panel label p {color:#31423c; font-weight:550}
.bhk-list {color:#26473c; font-size:14px; font-variant-numeric:tabular-nums}
.bhk-list div {display:grid; grid-template-columns:1.3fr 1fr 1fr; padding:7px 12px; text-align:right; border-bottom:1px solid #edf2ee}
.bhk-list div:first-child {background:#edf6f1; border-radius:8px; color:#146350}
.bhk-list div>*:first-child {text-align:left}
.bhk-list i {display:inline-block; width:10px; height:10px; border-radius:50%; margin-right:8px}
.st-key-scatter_panel, .st-key-bhk_panel, .st-key-box_panel, .st-key-distribution_panel { box-shadow:0 3px 10px #213e310a}
.st-key-scatter_panel label p {color:#31423c; font-weight:550}
.st-key-scatter_panel [data-baseweb="select"]>div {background:white; border:1px solid #d2dcd6; border-radius:10px}
.st-key-scatter_panel [data-testid="stBaseButton-tertiary"] {color:#146350}
.listing-summary {display:grid; grid-template-columns:repeat(4,1fr); background:#edf6f1;
  color:#45665b; padding:16px 0; font-size:14px; border-radius:12px; line-height:1.35}
.listing-summary div {padding:0 20px; border-left:1px solid #cddfd5}
.listing-summary div:first-child {border:0}
.listing-summary strong {display:block; margin-top:4px; font-size:21px; letter-spacing:-.5px; color:#104f40}
.listing-summary small {font-size:13px; letter-spacing:0; font-weight:400; color:#526b62}
@media(max-width:900px){
  .listing-summary {grid-template-columns:1fr 1fr; row-gap:16px; font-size:13px}
  .listing-summary div {padding:0 10px}
  .listing-summary div:nth-child(odd) {border:0}
  .listing-summary strong {font-size:16px}
}
:is(.st-key-map_panel, .st-key-scatter_panel, .st-key-bhk_panel, .st-key-box_panel, .st-key-distribution_panel, .st-key-budget_panel) h3 {font-size:21px; color:#172e29; padding:0}
:is(.st-key-map_panel, .st-key-scatter_panel, .st-key-bhk_panel, .st-key-box_panel, .st-key-distribution_panel, .st-key-budget_panel) [data-testid="stPlotlyChart"] {border-radius:12px; overflow:hidden}
@media(max-width:700px){:is(.st-key-map_panel, .st-key-scatter_panel, .st-key-bhk_panel, .st-key-box_panel, .st-key-distribution_panel, .st-key-budget_panel) {padding:12px; margin-top:16px}}
</style>""")
dashboard = st.components.v2.component(
    "nestwise_dashboard",
    html=(ui / "index.html").read_text(),
    css=(ui / "styles.css").read_text(),
    js=(ui / "dashboard.js").read_text(),
)
view = dashboard(
    key="nestwise",
    default={"map_view": "off"},
    data={
        "map_view": st.session_state.get("nestwise", {}).get("map_view", "off"),
        "options": input_options,
        "example": example,
        "result": st.session_state.result,
        "response_id": st.session_state.get("response_id", 0),
        "error": st.session_state.get("error"),
        "markets": market_data(),
    },
    on_request_change=update_price,
    on_map_view_change=lambda: None,
)

if view.map_view in ("mobile", "desktop"):
    mobile = view.map_view == "mobile"
    with st.container(key="analytics_tabs"):
        section = st.segmented_control("Analytics view", ["Overview", "Budget Explorer"],
                                       default="Overview", required=True, label_visibility="collapsed")
    if section == "Budget Explorer":
        with st.container(key="budget_panel"):
            show_budget(mobile)
        st.stop()

    with st.container(key="map_panel"):
        st.subheader("Average price per sq ft", anchor=False)
        fig = create_map(mobile=mobile)
        st.plotly_chart(fig, theme=None, width="stretch", config={"displaylogo": False})
        st.caption(
            "Hover or tap for listing averages. Darker sectors have higher rates. "
            "Dots mark four localities using their CSV coordinates. Larger dots mean more built-up area. "
            "[GMDA sector boundaries](https://onemapdepts.gmda.gov.in/server/rest/services/onemap/Boundary_GMDA/MapServer/67)"
        )

    with st.container(key="scatter_panel"):
        show_area_price(mobile)

    with st.container(key="bhk_panel"):
        show_bhk(mobile)

    with st.container(key="box_panel"):
        show_box_plot(mobile)

    with st.container(key="distribution_panel"):
        show_distribution(mobile)

if view.map_view == "insights":
    with st.container(key="budget_panel"):
        show_insights()
