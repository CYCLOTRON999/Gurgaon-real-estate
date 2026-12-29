from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st


def load_listings():
    df = pd.read_csv(Path(__file__).parent / "dataset" / "data_viz1.csv")
    df["sector"] = df["sector"].str.title()
    return df


def sector_options(df):
    # Sort sectors by number so Sector 2 comes before Sector 10.
    sector_numbers = df["sector"].str.extract(r"(\d+)")[0].astype(float)
    sectors = df.loc[sector_numbers.sort_values().index, "sector"].unique()
    return sectors.tolist()


def filter_listings(df, sectors, property_type, bedrooms, price_range, area_range):
    if sectors:
        df = df[df["sector"].isin(sectors)]
    if property_type != "All":
        df = df[df["property_type"] == property_type.lower()]
    if bedrooms:
        df = df[df["bedRoom"].isin(bedrooms)]

    df = df[df["price"].between(price_range[0], price_range[1])]
    df = df[df["built_up_area"].between(area_range[0], area_range[1])]
    return df


def create_scatter_plot(mobile=False, df=None, show_medians=False):
    if df is None:
        df = load_listings()

    # Each dot represents one property listing.
    fig = px.scatter(
        df, x="built_up_area", y="price", color="bedRoom",
        labels={"built_up_area": "Built-up area (sq ft)", "price": "Asking price (₹ crore)",
                "bedRoom": "Bedrooms"},
        hover_name="sector", hover_data={"property_type": True},
        color_continuous_scale="Plasma", range_color=[1, 10],
        opacity=0.7, template="plotly_white"
    )

    fig.update_traces(
        marker_size=10 if len(df) < 150 else (6 if mobile else 8),
        hovertemplate=(
            "<b>%{hovertext} · %{customdata[0]}</b><br>"
            "Area %{x:,.0f} sq ft<br>Price ₹%{y:.2f} Cr<br>"
            "Bedrooms %{marker.color:.0f}<extra></extra>"
        )
    )
    if show_medians:
        fig.add_vline(x=df["built_up_area"].median(), line_dash="dot", line_color="#146350")
        fig.add_hline(y=df["price"].median(), line_dash="dot", line_color="#146350")

    fig.update_xaxes(tickformat=",.0f", nticks=5 if mobile else 8, gridcolor="#e7eeea",
                     rangemode="nonnegative")
    fig.update_yaxes(gridcolor="#e7eeea", rangemode="nonnegative")
    fig.update_layout(
        height=400 if mobile else 460,
        font_color="#425b54",
        margin=dict(l=0, r=12, t=20, b=0),
        coloraxis_colorbar=dict(
            orientation="h", x=0.5, xanchor="center", y=-0.22, yanchor="top",
            len=1 if mobile else 0.55, thickness=10, tick0=1, dtick=1
        )
    )
    return fig


def reset_filters(max_price, max_area):
    st.session_state.plot_sectors = []
    st.session_state.plot_type = "All"
    st.session_state.plot_rooms = []
    st.session_state.plot_price = (0.0, max_price)
    st.session_state.plot_area = (0, max_area)
    st.session_state.plot_medians = False


@st.fragment
def show_area_price(mobile=False):
    df = load_listings()
    sectors = sector_options(df)
    bedrooms = sorted(df["bedRoom"].astype(int).unique().tolist())
    max_price = float(int(df["price"].max()) + 1)
    max_area = (int(df["built_up_area"].max()) // 500 + 1) * 500

    with st.container(horizontal=True, vertical_alignment="center"):
        st.subheader("Area vs Price", anchor=False)
        st.button("Reset", icon=":material/restart_alt:", type="tertiary",
                  on_click=reset_filters, args=(max_price, max_area))

    left, middle, right = st.columns([4, 3, 3])
    selected = left.multiselect("Sector / Locality", sectors, placeholder="All localities",
                                key="plot_sectors")
    kind = middle.segmented_control("Property type", ["All", "Flat", "House"],
                                    default="All", required=True, width="stretch", key="plot_type")
    rooms = right.multiselect("Bedrooms", bedrooms, placeholder="Any number",
                              key="plot_rooms")

    left, right = st.columns(2, gap="medium")
    price = left.slider("Asking price (₹ crore)", 0.0, max_price, (0.0, max_price),
                        step=0.05, format="₹%.2f Cr", key="plot_price")
    area = right.slider("Built-up area (sq ft)", 0, max_area, (0, max_area),
                        step=50, key="plot_area")

    matches = filter_listings(df, selected, kind, rooms, price, area)
    if matches.empty:
        st.info("No listings match these filters. Widen a range or choose Reset to see all listings.")
        return

    st.html(f"""
        <div class="listing-summary" aria-live="polite">
          <div>Matching listings<strong>{len(matches):,} <small>of {len(df):,}</small></strong></div>
          <div>Median price<strong>₹{matches['price'].median():.2f} Cr</strong></div>
          <div>Median area<strong>{matches['built_up_area'].median():,.0f} sq ft</strong></div>
          <div>Median rate<strong>₹{matches['price_per_sqft'].median():,.0f} / sq ft</strong></div>
        </div>
    """)
    show_medians = st.toggle("Show median lines", key="plot_medians",
                             help="The vertical line marks median area and the horizontal line marks median price.")
    fig = create_scatter_plot(mobile=mobile, df=matches, show_medians=show_medians)
    st.plotly_chart(fig, theme=None, width="stretch", config={"displaylogo": False})
    st.caption("Each dot is one listing. Colour shows bedroom count. Hover or tap for details.")


if __name__ == "__main__":
    fig = create_scatter_plot()
    fig.show()
