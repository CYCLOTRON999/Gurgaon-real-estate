import numpy as np
import plotly.express as px
import streamlit as st
from scipy.stats import gaussian_kde

from area_price import load_listings, sector_options
from bhk_chart import colors


def select_locality(df, key):
    sector = st.selectbox("Sector / Locality", ["Overall"] + sector_options(df), key=key)
    if sector != "Overall":
        df = df[df["sector"] == sector]
    return df


def display_chart(fig, mobile):
    fig.update_layout(
        template="plotly_white", font_color="#314f46",
        height=370 if mobile else 425, margin=dict(l=0, r=12, t=18, b=0)
    )
    fig.update_yaxes(gridcolor="#e7eeea", rangemode="tozero")
    st.plotly_chart(fig, theme=None, width="stretch", config={"displaylogo": False})


def money(price):
    if price < 1:
        return f"₹{price * 100:.1f}".removesuffix(".0") + " lakh"
    if round(price, 3) != round(price, 2):
        return f"₹{price:.3f} Cr"
    return f"₹{price:.2f} Cr"


def bedroom_insight(df):
    counts = df["bedRoom"].astype(int).value_counts()
    common = counts.index[0]
    prices = df.loc[df["bedRoom"] == common, "price"]
    if len(prices) < 10:
        return "Each bedroom group has fewer than 10 listings. A few unusual prices could change the comparison considerably."

    low, high = prices.quantile([0.25, 0.75])
    text = (f"The most common size is **{common} BHK** ({len(prices):,} listings). "
            f"The middle half of its asking prices range from **{money(low)} to {money(high)}**.")
    if len(counts) < 2 or counts.iloc[1] < 10:
        return text + " No other bedroom group has enough listings for a comparison."

    # Compare the two most common bedroom counts in the current selection.
    small, large = sorted(counts.index[:2])
    medians = df.groupby("bedRoom")["price"].median()
    gap = medians[large] - medians[small]
    if abs(gap) < 0.001:
        return text + f" {small} BHK and {large} BHK homes have nearly identical median asking prices."
    direction = "higher" if gap > 0 else "lower"
    return (text + f" The median asking price for a {large} BHK is **{money(abs(gap))} {direction}** "
            f"than for a {small} BHK. Floor area and location can also affect this gap.")


def distribution_insight(df):
    flats = df.loc[df["property_type"] == "flat", "price"]
    houses = df.loc[df["property_type"] == "house", "price"]
    if min(len(flats), len(houses)) < 10:
        kind, prices = ("flats", flats) if len(flats) >= len(houses) else ("houses", houses)
        if len(prices) < 10:
            return "There are fewer than 10 listings of each type. Try a wider selection to compare asking prices."
        low, high = prices.quantile([0.25, 0.75])
        return (f"The middle half of asking prices for {kind} falls between **{money(low)} and {money(high)}**. "
                "There are too few listings of the other type for a comparison.")

    # Use the median flat price as a budget that adapts to the filters.
    budget = flats.median()
    flat_share = (flats <= budget).mean()
    house_share = (houses <= budget).mean()
    text = (f"With a budget of **{money(budget)}** (the median flat price), "
            f"**{flat_share:.0%} of flats** and **{house_share:.0%} of houses** "
            "in this selection were listed within budget.")
    if flats.quantile(0.75) >= houses.quantile(0.25) and houses.quantile(0.75) >= flats.quantile(0.25):
        text += " The middle price ranges overlap, so it’s worth comparing both types at similar sizes."
    return text


def show_takeaway(text):
    with st.container(border=True):
        st.markdown(":material/lightbulb: **What this means**")
        st.markdown(text)


@st.fragment
def show_box_plot(mobile=False):
    st.subheader("Price by bedroom count", anchor=False)
    left, right = st.columns(2)
    with left:
        df = select_locality(load_listings(), "box_sector")
    kind = right.segmented_control("Property type", ["All", "Flat", "House"],
                                   required=True, default="All", width="stretch", key="box_type")
    if kind != "All":
        df = df[df["property_type"] == kind.lower()]
    if df.empty:
        st.info("No matching listings here. Choose All or another locality.")
        return

    df = df.sort_values("bedRoom")
    df["Bedrooms"] = df["bedRoom"].astype(int).astype(str)
    palette = {str(i + 1): color for i, color in enumerate(colors)}
    fig = px.box(df, x="Bedrooms", y="price", color="Bedrooms",
                 color_discrete_map=palette, points="outliers",
                 labels={"price": "Asking price (₹ crore)"})
    fig.update_layout(showlegend=False)
    fig.update_xaxes(type="category")
    fig.update_traces(quartilemethod="linear", marker_size=5, line_width=1.6)
    display_chart(fig, mobile)
    st.caption(f"{len(df):,} listings · The line inside each box marks the median. "
               "The box covers the middle 50% of prices. Dots show outliers.")
    show_takeaway(bedroom_insight(df))


@st.fragment
def show_distribution(mobile=False):
    st.subheader("Price distribution · Flats vs houses", anchor=False)
    left, right = st.columns(2)
    with left:
        df = select_locality(load_listings(), "distribution_sector")
    rooms = right.multiselect("Bedrooms", sorted(df["bedRoom"].astype(int).unique().tolist()),
                              placeholder="All bedrooms", key="distribution_rooms")
    if rooms:
        df = df[df["bedRoom"].isin(rooms)]
    if df.empty:
        st.info("Clear the bedroom filter or choose another locality.")
        return

    df = df.copy()
    df["Type"] = df["property_type"].str.title()
    palette = {"Flat": "#14785f", "House": "#d67936"}
    # Use equal price intervals and normalise each property type separately.
    width = 0.5 if df["price"].max() > 10 else 0.25
    fig = px.histogram(df, x="price", color="Type", barmode="overlay",
                       histnorm="percent", opacity=0.48, color_discrete_map=palette,
                       category_orders={"Type": ["Flat", "House"]},
                       labels={"price": "Asking price (₹ crore)"})
    fig.update_traces(xbins=dict(start=0, size=width),
                      hovertemplate="%{x} Cr · %{y:.1f}%<extra>%{fullData.name}</extra>")
    notes = []
    for kind, color in palette.items():
        prices = df.loc[df["Type"] == kind, "price"]
        if prices.empty:
            notes.append(f"{kind} · No listings")
            continue
        notes.append(f"{kind} · {len(prices):,} listed · Median ₹{prices.median():.2f} Cr")
        # Only draw a smooth curve when there are enough different prices.
        if len(prices) >= 10 and prices.nunique() > 1:
            x = np.linspace(0, prices.max() + width, 400)
            density = gaussian_kde(prices)
            y = (density(x) + density(-x)) * width * 100
            fig.add_scatter(x=x, y=y, mode="lines", line=dict(color=color, width=2.5),
                            legendgroup=kind, showlegend=False, hoverinfo="skip")

    fig.update_layout(legend=dict(orientation="h", title_text="", y=1.03, yanchor="bottom"),
                      bargap=0.05)
    fig.update_yaxes(title="Share within type", ticksuffix="%")
    st.caption("  |  ".join(notes))
    display_chart(fig, mobile)
    st.caption(f"Each bar shows the share of flats or houses in a ₹{width:.2f} Cr price band. "
               "Curves show the smoothed distribution for groups with at least 10 listings and varying prices.")
    show_takeaway(distribution_insight(df))
