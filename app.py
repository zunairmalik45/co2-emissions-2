import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

# ------------------------------------------------------------
# CO2 EMISSIONS EXPLORER
# Research question:
# Who is really responsible for climate change, and is anyone
# actually reducing their emissions?
# ------------------------------------------------------------

st.set_page_config(
    page_title="CO2 Emissions Explorer",
    page_icon="🌍",
    layout="wide"
)

BLUE_DARK = "#174A7E"
BLUE_MEDIUM = "#3979B9"
BLUE_LIGHT = "#2A9D8F"
GROUP_COLOURS = {"High": BLUE_DARK, "Medium": BLUE_MEDIUM, "Low": BLUE_LIGHT}
FUEL_COLOURS = {"Coal": BLUE_DARK, "Oil": BLUE_MEDIUM, "Gas": BLUE_LIGHT}
DATA_DIR = Path(__file__).parent / "data"

@st.cache_data
def load_data():
    clean_path = DATA_DIR / "co2_cleaned.csv"
    original_path = DATA_DIR / "owid-co2-data.csv"
    clean = pd.read_csv(clean_path)
    original = pd.read_csv(original_path, low_memory=False)
    clean["year"] = pd.to_numeric(clean["year"], errors="coerce")
    original["year"] = pd.to_numeric(original["year"], errors="coerce")
    clean = clean.dropna(subset=["year"]).copy()
    original = original.dropna(subset=["year"]).copy()
    clean["year"] = clean["year"].astype(int)
    original["year"] = original["year"].astype(int)
    return clean, original

try:
    data, original = load_data()
except Exception as exc:
    st.error("The dashboard could not load its data files.")
    st.write("Check that both CSV files are inside the app's `data` folder.")
    st.exception(exc)
    st.stop()

countries = sorted(data["country"].dropna().unique())
min_year = max(1990, int(data["year"].min()))
max_year = min(2023, int(data["year"].max()))

st.title("🌍 CO2 EMISSIONS EXPLORER")
st.markdown(
    "**Research question:** Who is really responsible for climate change, "
    "and is anyone actually reducing their emissions?"
)
st.caption(
    "Explore territorial fossil-fuel and industrial CO₂ emissions using "
    "Our World in Data country-level records."
)

# Sidebar controls
st.sidebar.header("Dashboard filters")
selected_year = st.sidebar.slider(
    "Select year", min_value=min_year, max_value=max_year,
    value=max_year, step=1
)
selected_country = st.sidebar.selectbox(
    "Select country for the trend chart",
    ["All countries"] + countries,
    index=0
)
st.sidebar.caption("The year filter updates the map and the main country comparisons.")

year_data = data[data["year"] == selected_year].copy()
available_year_data = year_data.dropna(subset=["co2"]).copy()

# Key indicators
total_for_year = original[
    (original["country"] == "World") &
    (original["year"] == selected_year)
]["co2"].dropna()
country_count = available_year_data["country"].nunique()
if not total_for_year.empty:
    world_total = total_for_year.iloc[0]
    c1, c2, c3 = st.columns(3)
    c1.metric(f"Global CO₂ emissions · {selected_year}", f"{world_total:,.0f} Mt")
    c2.metric("Countries/territories with data", f"{country_count:,}")
    c3.metric("Selected year", str(selected_year))
else:
    c1, c2, c3 = st.columns(3)
    c1.metric("Countries/territories with data", f"{country_count:,}")
    c2.metric("Selected year", str(selected_year))
    c3.metric("Data period", f"{min_year}–{max_year}")

st.info(
    f"Showing country-level data for {selected_year}. "
    "A missing value means the source does not report a value; it is not treated as zero."
)

# 1. World map
st.subheader("1. Global CO₂ emissions by country")
map_df = available_year_data.dropna(subset=["iso_code"])
if not map_df.empty:
    fig_map = px.choropleth(
        map_df, locations="iso_code", color="co2", hover_name="country",
        hover_data={"co2": ":,.2f", "iso_code": False},
        color_continuous_scale="Blues", projection="natural earth",
        labels={"co2": "CO₂ emissions (Mt)"},
        title=f"CO₂ Emissions by Country ({selected_year})"
    )
    fig_map.update_layout(template="plotly_white", height=570, margin=dict(l=0, r=0, t=55, b=0))
    st.plotly_chart(fig_map, use_container_width=True)
else:
    st.warning("No mapped country records are available for this year.")

# 2. Global / selected country trend
st.subheader("2. CO₂ emissions over time")
trend_name = "World" if selected_country == "All countries" else selected_country
trend_data = original[
    (original["country"] == trend_name) &
    (original["year"].between(1990, selected_year))
].dropna(subset=["co2"]).sort_values("year")
if not trend_data.empty:
    title = "Global CO₂ Emissions Over Time" if trend_name == "World" else f"CO₂ Emissions Over Time: {trend_name}"
    fig_trend = px.line(
        trend_data, x="year", y="co2", markers=True, title=title,
        labels={"year": "Year", "co2": "CO₂ emissions (Mt)"}
    )
    fig_trend.update_traces(line=dict(color=BLUE_DARK, width=3), marker=dict(color=BLUE_MEDIUM, size=5))
    fig_trend.update_layout(template="plotly_white", height=430, hovermode="x unified")
    st.plotly_chart(fig_trend, use_container_width=True)
else:
    st.warning("No trend data is available for this selection.")

# 3. Top 10 emitters
st.subheader(f"3. Top 10 CO₂ emitting countries/territories ({selected_year})")
top_data = available_year_data.nlargest(10, "co2").sort_values("co2")
if not top_data.empty:
    fig_top = px.bar(
        top_data, x="co2", y="country", orientation="h",
        color="co2", color_continuous_scale=["#9CC3E6", BLUE_MEDIUM, BLUE_DARK],
        title=f"Top 10 CO₂ Emitters ({selected_year})",
        labels={"co2": "CO₂ emissions (Mt)", "country": "Country/territory"}
    )
    fig_top.update_layout(template="plotly_white", height=500, coloraxis_showscale=False)
    st.plotly_chart(fig_top, use_container_width=True)
    with st.expander("View top-emitter data"):
        st.dataframe(top_data[["country", "co2", "co2_per_capita"]].rename(
            columns={"country":"Country/territory", "co2":"CO₂ (Mt)", "co2_per_capita":"CO₂ per capita (tonnes/person)"}
        ).sort_values("CO₂ (Mt)", ascending=False), use_container_width=True, hide_index=True)

# 4. Fuel breakdown
st.subheader(f"4. Coal, oil and gas contributions ({selected_year})")
fuel_columns = [c for c in ["coal_co2", "oil_co2", "gas_co2"] if c in year_data.columns]
fuel_top = available_year_data.nlargest(10, "co2")
if fuel_columns and not fuel_top.empty:
    fuel_long = fuel_top.melt(
        id_vars=["country"], value_vars=fuel_columns,
        var_name="fuel", value_name="emissions"
    ).dropna(subset=["emissions"])
    fuel_long["fuel"] = fuel_long["fuel"].map(
        {"coal_co2":"Coal", "oil_co2":"Oil", "gas_co2":"Gas"}
    )
    fig_fuel = px.bar(
        fuel_long, x="country", y="emissions", color="fuel", barmode="stack",
        color_discrete_map=FUEL_COLOURS,
        title=f"Fossil Fuel CO₂ Emissions in the Top 10 Emitters ({selected_year})",
        labels={"country":"Country/territory", "emissions":"CO₂ emissions (Mt)", "fuel":"Fuel source"}
    )
    fig_fuel.update_layout(template="plotly_white", height=520, xaxis_tickangle=-35)
    st.plotly_chart(fig_fuel, use_container_width=True)
    st.caption("Fuel-source values can be missing. The chart displays reported values only.")
else:
    st.warning("Fuel-source data is not available for this year.")

# 5. GDP vs CO2
st.subheader("5. GDP and CO₂ emissions relationship")
gdp_years = original[
    (original["year"] <= selected_year) &
    original["gdp"].notna() & original["co2"].notna() &
    original["population"].notna()
]["year"]
if not gdp_years.empty:
    gdp_year = int(gdp_years.max())
    scatter_data = original[
        (original["year"] == gdp_year) &
        original["gdp"].notna() & original["co2"].notna() &
        original["population"].notna()
    ].copy()
    scatter_data = scatter_data[
        (scatter_data["gdp"] > 0) & (scatter_data["co2"] > 0) &
        (scatter_data["population"] > 0)
    ]
    group_means = (
        data[data["year"].between(2019, 2023)]
        .groupby("country")["co2"].mean()
        .reset_index(name="average_co2_2019_2023")
    )
    low_limit = group_means["average_co2_2019_2023"].quantile(1/3)
    high_limit = group_means["average_co2_2019_2023"].quantile(2/3)
    def emitter_group(v):
        if pd.isna(v): return None
        if v <= low_limit: return "Low"
        if v <= high_limit: return "Medium"
        return "High"
    group_means["emitter_group"] = group_means["average_co2_2019_2023"].apply(emitter_group)
    scatter_data = scatter_data.merge(group_means[["country","emitter_group"]], on="country", how="left")
    scatter_data = scatter_data.dropna(subset=["emitter_group"])
    fig_scatter = px.scatter(
        scatter_data, x="gdp", y="co2", size="population",
        color="emitter_group", hover_name="country",
        color_discrete_map=GROUP_COLOURS,
        title=f"GDP vs CO₂ Emissions by Country ({gdp_year})",
        labels={"gdp":"GDP (dataset units)", "co2":"CO₂ emissions (Mt)", "population":"Population", "emitter_group":"Emitter group"}
    )
    fig_scatter.update_xaxes(type="log")
    fig_scatter.update_layout(template="plotly_white", height=580)
    st.plotly_chart(fig_scatter, use_container_width=True)
    st.caption("The x-axis is logarithmic. This is a descriptive association, not evidence that GDP alone causes emissions.")
else:
    st.warning("GDP and CO₂ data are not available for this period.")

# Analysis section
st.divider()
st.header("WHO IS REDUCING THEIR EMISSIONS?")

# 6. Changes 1990-2023
comparison = data[data["year"].isin([1990, 2023])].pivot_table(
    index="country", columns="year", values="co2", aggfunc="first"
)
if 1990 in comparison.columns and 2023 in comparison.columns:
    comparison = comparison.dropna(subset=[1990, 2023]).copy()
    comparison["change_mt"] = comparison[2023] - comparison[1990]
    comparison["status"] = comparison["change_mt"].apply(
        lambda x: "Reduced" if x < 0 else ("Increased" if x > 0 else "Unchanged")
    )
    st.subheader("6. Countries with the largest increases and reductions (1990–2023)")
    change_plot = pd.concat([
        comparison.nlargest(15, "change_mt"),
        comparison.nsmallest(15, "change_mt")
    ]).reset_index()
    fig_changes = px.bar(
        change_plot, x="change_mt", y="country", color="status",
        orientation="h",
        color_discrete_map={"Reduced":BLUE_LIGHT, "Increased":BLUE_DARK, "Unchanged":BLUE_MEDIUM},
        title="Top 15 Increases and Top 15 Reductions in CO₂ Emissions",
        labels={"change_mt":"Change in CO₂ emissions (Mt)", "country":"Country/territory", "status":"Change"}
    )
    fig_changes.update_traces(texttemplate="%{x:,.0f} Mt", textposition="outside", cliponaxis=False)
    fig_changes.update_layout(template="plotly_white", height=900, margin=dict(l=140,r=100), yaxis={"categoryorder":"total ascending"})
    st.plotly_chart(fig_changes, use_container_width=True)
    reduced = int((comparison["change_mt"] < 0).sum())
    increased = int((comparison["change_mt"] > 0).sum())
    unchanged = int((comparison["change_mt"] == 0).sum())
    a,b,c = st.columns(3)
    a.metric("Reduced", reduced)
    b.metric("Increased", increased)
    c.metric("Unchanged", unchanged)
    with st.expander("View all countries with comparable 1990 and 2023 values"):
        show = comparison.reset_index().sort_values("change_mt")
        st.dataframe(show.rename(columns={1990:"CO₂ 1990 (Mt)",2023:"CO₂ 2023 (Mt)","change_mt":"Change (Mt)","status":"Status"}),
                     use_container_width=True, hide_index=True)
    st.caption("This compares the two endpoint years only; it does not show whether emissions declined continuously between them.")
else:
    st.warning("The 1990–2023 comparison could not be calculated from the cleaned dataset.")

# 7. Per-capita
st.subheader("7. Top 10 CO₂ emissions per person (2023)")
per_capita = data[(data["year"] == 2023) & data["co2_per_capita"].notna()].nlargest(10, "co2_per_capita").sort_values("co2_per_capita")
if not per_capita.empty:
    fig_pc = px.bar(
        per_capita, x="co2_per_capita", y="country", orientation="h",
        color="co2_per_capita", color_continuous_scale=[BLUE_LIGHT, BLUE_MEDIUM, BLUE_DARK],
        title="Top 10 by CO₂ Emissions per Capita (2023)",
        labels={"co2_per_capita":"CO₂ per capita (tonnes/person)", "country":"Country/territory"}
    )
    fig_pc.update_layout(template="plotly_white", height=520, coloraxis_showscale=False)
    st.plotly_chart(fig_pc, use_container_width=True)
    st.dataframe(per_capita[["country","co2_per_capita","co2"]].rename(
        columns={"country":"Country/territory","co2_per_capita":"CO₂ per capita (tonnes/person)","co2":"Total CO₂ (Mt)"}
    ).sort_values("CO₂ per capita (tonnes/person)", ascending=False), use_container_width=True, hide_index=True)

# 8. Cumulative
st.subheader("8. Cumulative country emissions (1990–2023)")
cumulative = (
    data[data["year"].between(1990, 2023)]
    .groupby("country")["co2"].sum(min_count=1)
    .reset_index(name="cumulative_co2")
    .nlargest(10, "cumulative_co2")
    .sort_values("cumulative_co2")
)
if not cumulative.empty:
    fig_cum = px.bar(
        cumulative, x="cumulative_co2", y="country", orientation="h",
        color="cumulative_co2", color_continuous_scale=[BLUE_LIGHT, BLUE_MEDIUM, BLUE_DARK],
        title="Top 10 by Cumulative CO₂ Emissions (1990–2023)",
        labels={"cumulative_co2":"Cumulative CO₂ emissions (Mt)", "country":"Country/territory"}
    )
    fig_cum.update_layout(template="plotly_white", height=520, coloraxis_showscale=False)
    st.plotly_chart(fig_cum, use_container_width=True)
    st.caption("Cumulative totals here cover 1990–2023 only, not the full historical period.")

# Data and methods notes
with st.expander("About the data, methods and limitations"):
    st.markdown("""
    - **Source:** Our World in Data, *CO₂ and Greenhouse Gas Emissions* dataset.
    - **Period:** Main dashboard controls cover 1990–2023.
    - **Measures:** CO₂ emissions are shown in million tonnes (Mt); per-capita values are tonnes per person.
    - **Coverage:** The cleaned dataset contains country and territory records with valid ISO-style codes.
    - **Missing data:** Missing values are retained as missing and are not assumed to be zero.
    - **Emitter groups:** Low, Medium and High groups are based on one-third and two-third quantiles of average country CO₂ emissions over 2019–2023.
    - **Cumulative chart:** Sums the available country-level annual CO₂ values from 1990 through 2023; it is not a measure of total historical responsibility.
    - **Interpretation:** Total emissions, per-capita emissions and cumulative emissions answer different questions. Endpoint changes do not establish continuous reductions or explain the causes of change.
    """)
st.markdown(
    "Data source: [Our World in Data – CO₂ and Greenhouse Gas Emissions](https://github.com/owid/co2-data)."
)
st.caption("CO₂ Emissions Explorer · Interactive data visualization project")
