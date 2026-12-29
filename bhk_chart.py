import plotly.express as px
import streamlit as st

from area_price import load_listings, sector_options


# Keep each bedroom count the same colour across sectors.
colors = ["#68bcb3", "#367eaa", "#116451", "#edae49", "#bd6854",
          "#8164a2", "#95b86b", "#a64470", "#536178", "#83542d"]


def bhk_counts(df, sector):
    if sector != "Overall":
        df = df[df["sector"] == sector]

    counts = df["bedRoom"].astype(int).value_counts().sort_index()
    counts = counts.reset_index(name="listings")
    counts["BHK"] = counts["bedRoom"].astype(str) + " BHK"
    counts["share"] = 100 * counts["listings"] / len(df)
    return counts


@st.fragment
def show_bhk(mobile=False):
    df = load_listings()
    left, right = st.columns([2, 1], vertical_alignment="center")
    left.subheader("BHK distribution", anchor=False)
    sector = right.selectbox("Sector / Locality", ["Overall"] + sector_options(df),
                             key="bhk_sector")
    counts = bhk_counts(df, sector)
    total = counts["listings"].sum()

    chart, legend = st.columns([5, 6], vertical_alignment="center")
    fig = px.pie(counts, names="BHK", values="listings", hole=0.62)
    fig.update_traces(
        sort=False, textinfo="percent", textposition="inside",
        marker_colors=[colors[n - 1] for n in counts["bedRoom"]],
        marker_line=dict(color="white", width=2),
        hovertemplate="<b>%{label}</b><br>%{value:,} listings · %{percent:.1%}<extra></extra>"
    )
    fig.update_layout(
        height=270 if mobile else 350, margin=dict(t=8, b=8, l=8, r=8),
        showlegend=False, uniformtext=dict(minsize=12, mode="hide"),
        annotations=[dict(text=f"<b>{total:,}</b><br>listings", showarrow=False,
                          x=0.5, y=0.5, font=dict(size=18, color="#104f40"))]
    )
    chart.plotly_chart(fig, theme=None, width="stretch", config={"displayModeBar": False})

    rows = ""
    for _, row in counts.iterrows():
        color = colors[row["bedRoom"] - 1]
        rows += f"""
        <div><span><i style="background:{color}"></i>{row['BHK']}</span>
        <span>{row['listings']:,}</span><strong>{row['share']:.1f}%</strong></div>
        """
    legend.html(f"""
        <div class="bhk-list">
          <div><b>Bedrooms</b><b>Listings</b><b>Share</b></div>
          {rows}
        </div>
    """)
    st.caption("Overall includes every listing in Gurgaon. This selection is independent of the Area vs Price filters.")
