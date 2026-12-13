"""Climate & Reproductive Health Dashboard — guided exploration and research findings."""
from pathlib import Path
import math

import numpy as np
import pandas as pd
import plotly.express as px
from scipy.stats import linregress
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(page_title="Climate & Reproductive Health Dashboard",
                   page_icon="🌍", layout="wide")
BASE_DIR = Path(__file__).resolve().parent
PROJECT_DIR = BASE_DIR.parent

# Warm Minimalist presentation only. Analytical colors remain distinct from UI colors.
WARM_CSS = """
<style>
:root {
  --warm-ivory: #F6F4EF;
  --warm-stone: #E5E0D7;
  --warm-sage: #B8C2B5;
  --warm-taupe: #8F8273;
  --warm-ink: #343630;
  --warm-muted: #50564C;
  --warm-border: #D8D3C9;
  --warm-accent: #52634F;
}
[data-testid="stAppViewContainer"], [data-testid="stApp"] {
  background: var(--warm-ivory);
  color: var(--warm-ink);
}
[data-testid="stHeader"] { background: rgba(246,244,239,.96); }
[data-testid="stSidebar"] {
  background: var(--warm-stone);
  border-right: 1px solid var(--warm-border);
}
/* Give descriptive navigation labels more room on desktop without locking mobile width. */
@media (min-width: 1100px) {
  [data-testid="stSidebar"][aria-expanded="true"],
  [data-testid="stSidebar"]:not([aria-expanded="false"]) { min-width: 345px; }
}
[data-testid="stSidebar"] [data-testid="stSidebarContent"] { padding-top: .35rem; }
[data-testid="stSidebar"] [data-testid="stSidebarUserContent"] {
  padding-left: 1rem;
  padding-right: 1rem;
}
[data-testid="stSidebar"] [data-testid="stSidebarUserContent"] > [data-testid="stVerticalBlock"] {
  gap: .8rem;
}
[data-testid="stSidebar"] [data-testid="stSidebarUserContent"] [role="radiogroup"] {
  gap: .15rem;
}
[data-testid="stSidebar"] [data-testid="stRadio"] label {
  padding: .28rem .45rem;
  align-items: flex-start;
}
[data-testid="stSidebar"] [data-testid="stRadio"] label p {
  line-height: 1.35;
  margin: 0;
}
[data-testid="stSidebar"] hr { margin-top: .35rem; margin-bottom: .35rem; }
[data-testid="stMainBlockContainer"], .main .block-container {
  max-width: 1400px;
  padding-top: 5rem; /* Clear the fixed Streamlit header so the study label is visible. */
  padding-bottom: 3rem;
}
[data-testid="stAppViewContainer"] h1 {
  font-size: clamp(1.9rem, 3vw, 2.7rem);
  letter-spacing: -.035em;
  line-height: 1.18;
  color: var(--warm-ink);
}
[data-testid="stAppViewContainer"] h2 {
  font-size: 1.65rem;
  letter-spacing: -.025em;
  margin-top: .65rem;
  color: var(--warm-ink);
}
[data-testid="stAppViewContainer"] h3 { font-size: 1.2rem; color: var(--warm-ink); }
[data-testid="stSidebar"] h1 { font-size: 1.5rem; letter-spacing: -.025em; }
[data-testid="stSidebar"] h2 { font-size: 1.15rem; }
[data-testid="stMarkdownContainer"] p, [data-testid="stMarkdownContainer"] li { line-height: 1.65; }
/* Captions and control labels must remain readable on ivory and warm stone. */
[data-testid="stCaptionContainer"], [data-testid="stCaptionContainer"] p,
[data-testid="stCaptionContainer"] span {
  color: var(--warm-muted) !important;
  opacity: 1 !important;
}
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p,
[data-testid="stSidebar"] [data-testid="stWidgetLabel"] p,
[data-testid="stSidebar"] [data-testid="stRadio"] label p {
  color: var(--warm-ink);
}
[data-testid="stSidebar"] [data-testid="stCaptionContainer"] p {
  color: var(--warm-muted) !important;
  line-height: 1.45;
}
[data-testid="stRadio"] label { border-radius: 7px; padding: .22rem .35rem; }
[data-testid="stSidebar"] [data-testid="stRadio"] label:has(input:checked) { background: var(--warm-sage); }
[data-testid="stSidebar"] [data-testid="stRadio"] label:hover { background: #D6DCD2; }
[data-testid="stMetric"] {
  background: #FFFFFF;
  border: 1px solid var(--warm-border);
  border-radius: 12px;
  padding: .95rem 1.05rem;
  min-height: 104px;
  box-shadow: 0 2px 5px rgba(52,54,48,.035);
}
[data-testid="stMetricLabel"] { color: var(--warm-muted); white-space: normal; }
[data-testid="stMetricLabel"] p { white-space: normal; line-height: 1.4; }
[data-testid="stMetricValue"] { color: var(--warm-ink); font-size: clamp(1.2rem, 2.1vw, 1.9rem); }
[data-testid="stVerticalBlockBorderWrapper"] > div { border-radius: 12px; }
[data-testid="stExpander"] details {
  background: #FFFFFF;
  border: 1px solid var(--warm-border);
  border-radius: 9px;
}
[data-testid="stExpander"] summary { font-weight: 550; }
[data-testid="stButton"] button, [data-testid="stDownloadButton"] button {
  border-radius: 8px;
  border-color: #B9B5AA;
  background: #FFFFFF;
  color: var(--warm-ink);
  font-weight: 550;
}
[data-testid="stButton"] button:hover, [data-testid="stDownloadButton"] button:hover {
  background: #E8EDE5;
  border-color: var(--warm-accent);
  color: var(--warm-ink);
}
[data-testid="stButton"] button:focus-visible, [data-testid="stDownloadButton"] button:focus-visible {
  outline: 2px solid var(--warm-accent);
  outline-offset: 2px;
}
[data-testid="stPlotlyChart"] {
  background: #FFFFFF;
  border: 1px solid var(--warm-border);
  border-radius: 12px;
  padding: .65rem;
}
[data-testid="stDataFrame"] { border-radius: 8px; }
[data-testid="stTabs"] [role="tablist"] { gap: .45rem; }
[data-testid="stTabs"] [role="tab"] { font-weight: 550; }
hr { border-color: var(--warm-border) !important; }
.study-kicker { color: var(--warm-accent); font-size: .75rem; font-weight: 700; letter-spacing: .11em; text-transform: uppercase; margin-bottom: .35rem; }
@media (max-width: 700px) {
  [data-testid="stMainBlockContainer"], .main .block-container { padding-left: 1rem; padding-right: 1rem; }
  [data-testid="stMetric"] { padding: .65rem; min-height: 88px; }
  [data-testid="stPlotlyChart"] { padding: .25rem; }
}
</style>
"""


def warm_chart(fig, *, target=st, **kwargs):
    """Apply a consistent light chart canvas; retain original traces and interactions."""
    fig.update_layout(template="plotly_white", font=dict(color="#343630", family="Arial, sans-serif", size=13),
                      paper_bgcolor="#FFFFFF", plot_bgcolor="#FFFFFF",
                      hoverlabel=dict(bgcolor="#FFFFFF", bordercolor="#D8D3C9", font_color="#343630"))
    # Only Cartesian chart grid styling; geographic projections stay unchanged.
    fig.update_xaxes(gridcolor="#EAE6DE", zerolinecolor="#B9B5AA", automargin=True)
    fig.update_yaxes(gridcolor="#EAE6DE", zerolinecolor="#B9B5AA", automargin=True)
    return target.plotly_chart(fig, theme=None, **kwargs)


REGIONS = {
    "EAS": "East Asia & Pacific", "ECS": "Europe & Central Asia",
    "LCN": "Latin America & Caribbean", "MEA": "Middle East & North Africa",
    "NAC": "North America", "SAS": "South Asia", "SSF": "Sub-Saharan Africa",
}

# Label, unit, source, definition, interpretation, color scale
INDICATORS = {
    "preterm_pct": ("Preterm birth rate", "% of live births", "WHO / UNICEF",
        "Live births occurring before 37 completed weeks of pregnancy.",
        "10% means approximately 10 preterm births per 100 live births. Higher values indicate higher burden.", "YlOrRd"),
    "stillbirth_per1000": ("Stillbirth rate", "per 1,000 total births", "UNICEF / UN IGME",
        "Number of stillbirths per 1,000 total births.",
        "20 means approximately 20 stillbirths per 1,000 total births. Higher values indicate higher burden.", "YlOrRd"),
    "temp_anomaly": ("Annual temperature anomaly", "°C", "FAOSTAT via KAPSARC",
        "Annual land temperature difference from the 1951–1980 reference average.",
        "+1.5°C means 1.5°C above the reference average, not an absolute temperature.", "RdBu_r"),
    "temp_anomaly_5yr": ("Five-year temperature anomaly", "°C", "Derived from FAOSTAT via KAPSARC",
        "Average annual anomaly over the selected year and four preceding years, where available.",
        "Higher positive values indicate more sustained warming relative to the reference average.", "RdBu_r"),
    "vulnerability": ("Climate vulnerability", "index (0–1)", "ND-GAIN",
        "Composite measure of climate exposure, sensitivity and adaptive capacity.",
        "Higher means more vulnerable. The index includes health and structural factors; it is not a pure measure of warming.", "YlOrRd"),
    "readiness": ("Adaptation readiness", "index (0–1)", "ND-GAIN",
        "Capacity to mobilize investment and resources for climate adaptation.",
        "Higher values indicate stronger readiness to adapt.", "Teal"),
    "gdp_per_capita": ("GDP per capita (PPP)", "constant 2021 international dollars", "World Bank WDI",
        "Economic output per person adjusted for purchasing power and inflation.",
        "Higher indicates greater economic output per person, not necessarily higher individual income or lower inequality.", "Teal"),
    "uhc_index": ("Healthcare coverage (UHC)", "service coverage index (0–100)", "World Bank / WHO",
        "Coverage of essential health services, including reproductive, maternal and child health services.",
        "Higher indicates broader service coverage. This is an index, not a percentage of insured people.", "Teal"),
}

PAGES = {
    "Start Here": ("Start here · What is this study?", "Learn what the project investigates, how to use the dashboard and what the indicators mean."),
    "Global Explorer": ("Global Explorer · World maps", "See where health, climate and socioeconomic indicators are higher or lower around the world."),
    "Country Explorer": ("Country Explorer · One country", "Investigate one country's health, climate and socioeconomic profile and changes over time."),
    "Relationship Explorer": ("Relationship Explorer · Compare indicators", "Explore whether two indicators tend to rise or fall together across countries."),
    "Country Comparison": ("Country Comparison · Two countries", "Compare two countries side by side and follow their trends from 2010 to 2020."),
    "Priority Countries": ("Priority Countries · Areas to investigate", "Find countries where relatively high warming and poor pregnancy outcomes overlap, and identify those with lower adaptation readiness."),
    "Research Findings": ("Research Findings · What we learned", "Explore the study's statistical results, prediction models, main conclusions and limitations."),
}


def indicator_guide(keys, expanded=False, heading="Indicator definitions, units and sources"):
    with st.expander(heading, expanded=expanded):
        for key in dict.fromkeys(keys):
            name, unit, source, definition, interpretation, _ = INDICATORS[key]
            st.markdown(f"**{name}** — {unit}")
            st.write(definition + " " + interpretation)
            st.caption(f"Source: {source}.")


def page_intro(page, instructions, example):
    st.header(page)
    st.write(PAGES[page][1])
    st.markdown(f"**How to use this page:** {instructions}")
    st.caption(f"Try this: {example}")


def start_here(data):
    st.header("Start here: climate, health and pregnancy outcomes")
    st.write("This project investigates how country-level climate conditions, healthcare coverage and socioeconomic factors relate to preterm births and stillbirths. It asks where adverse outcomes are concentrated, whether climate associations persist after socioeconomic adjustment, and how well these indicators predict health outcomes in countries not used to train a model.")
    st.write("Designed for public health professionals, researchers and anyone interested in the evidence. No statistical background or access to project notebooks is required.")
    a,b,c = st.columns(3)
    a.metric("Countries and areas", data.iso3.nunique())
    b.metric("Country-year records", f"{len(data):,}", help="One row for one country or area in one calendar year; not one pregnancy.")
    c.metric("Study period", "2010–2020")
    st.caption("Each observation describes a country or area in a year. Not every indicator is available for every observation.")
    st.subheader("Choose a question to explore")
    sections = list(PAGES.items())[1:]
    for i in range(0, len(sections), 2):
        for col, (page, (nav, description)) in zip(st.columns(2), sections[i:i+2]):
            with col:
                with st.container(border=True):
                    st.markdown(f"**{nav}**")
                    st.write(description)
                    st.button(f"Open {page}", key=f"start_{page}", on_click=lambda destination=page: st.session_state.update(page=destination))
    st.subheader("Understand the data")
    indicator_guide(list(INDICATORS), expanded=True, heading="Glossary: the eight main indicators")
    st.markdown("**How to read the dashboard:** Hover over a chart or map for exact values. Use sidebar controls to change what is displayed. Expand information sections for definitions and detailed methods. N/A or missing values mean that the data are unavailable, not zero.")
    st.info("The interactive explorers describe selected observations. Research Findings presents fixed study-wide results. Priority flags are relative screening indicators, not diagnoses or validated predictions of future risk. No country-level association establishes causation.")


@st.cache_data
def load_data():
    data = pd.read_csv(PROJECT_DIR / "data/master_dataset.csv")
    required = {"iso3", "country_name", "year", "region", *INDICATORS}
    missing = required - set(data.columns)
    if missing:
        raise ValueError("Missing dataset columns: " + ", ".join(sorted(missing)))
    if data.duplicated(["iso3", "year"]).any():
        raise ValueError("Duplicate country-year records found.")
    data["region_name"] = data["region"].map(REGIONS).fillna("Unknown region")
    return data


def label(key):
    return INDICATORS[key][0]


def format_value(key, value):
    if pd.isna(value):
        return "N/A"
    if key == "gdp_per_capita":
        return f"{value:,.0f} int. $"
    if key == "preterm_pct":
        return f"{value:.2f}%"
    if key.startswith("temp_anomaly"):
        return f"{value:+.2f}°C"
    if key in ("readiness", "vulnerability"):
        return f"{value:.3f}"
    return f"{value:.2f}"


def filter_data(data, year, region, gdp_range, uhc_range, gdp_max):
    result = data.loc[data["year"].eq(year)].copy()
    if region != "All regions":
        result = result.loc[result["region_name"].eq(region)]
    if tuple(gdp_range) != (0, gdp_max):
        result = result.loc[result["gdp_per_capita"].between(*gdp_range)]
    if tuple(uhc_range) != (0, 100):
        result = result.loc[result["uhc_index"].between(*uhc_range)]
    return result


def color_limits(data, key):
    if key in ("vulnerability", "readiness"):
        return 0, 1
    if key == "uhc_index":
        return 0, 100
    values = data[key].dropna()
    if values.empty:
        return 0, 1
    if key.startswith("temp_anomaly"):
        bound = max(abs(values.min()), abs(values.max()), 0.1)
        return -bound, bound
    return 0, max(float(values.max()), 1)


def make_map(data, annual, filtered, key):
    name, unit, _, _, _, scale = INDICATORS[key]
    available = filtered.dropna(subset=[key])
    unavailable = filtered.loc[filtered[key].isna()]
    excluded = annual.loc[~annual["iso3"].isin(filtered["iso3"])]
    fig = go.Figure()
    # Separate traces distinguish filtered-out countries from missing observations.
    for rows, color, reason in [(excluded, "#B9BEC5", "Excluded by filters"),
                                 (unavailable, "#9386B4", "Indicator unavailable")]:
        if not rows.empty:
            fig.add_trace(go.Choropleth(
                locations=rows["iso3"], locationmode="ISO-3", z=[0]*len(rows),
                text=rows["country_name"], customdata=rows[["iso3"]].to_numpy(),
                colorscale=[[0, color], [1, color]], zmin=0, zmax=1,
                showscale=False, marker_line_color="#F7F8FA", marker_line_width=0.45,
                hovertemplate="%{text}<br>"+reason+"<extra></extra>", name=reason))
    if not available.empty:
        low, high = color_limits(data, key)
        fig.add_trace(go.Choropleth(
            locations=available["iso3"], locationmode="ISO-3", z=available[key],
            text=available["country_name"], customdata=available[["iso3"]].to_numpy(),
            colorscale=scale, zmin=low, zmax=high,
            marker_line_color="#F7F8FA", marker_line_width=0.45,
            colorbar=dict(title=dict(text=unit), orientation="h", x=0.5, xanchor="center", y=-0.06, len=0.65, thickness=14),
            hovertemplate="%{text}<br>"+name+": %{z:,.2f}<br>"+unit+"<extra></extra>",
            name=name))
    fig.update_geos(projection_type="natural earth", projection_scale=1, fitbounds=False,
        center=dict(lon=0, lat=10), lataxis_range=[-60, 85], lonaxis_range=[-180, 180],
        showframe=False, showcoastlines=False, showcountries=True,
        countrycolor="#AAA79F", showland=True, landcolor="#EDEBE5",
        showocean=True, oceancolor="#F2F4F2", bgcolor="rgba(0,0,0,0)")
    fig.update_layout(height=510, margin=dict(l=0,r=0,t=10,b=65),
        paper_bgcolor="rgba(0,0,0,0)", clickmode="event+select", showlegend=False)
    return fig


def open_profile(iso, year):
    # Button callbacks run before Streamlit creates widgets for the next rerun.
    st.session_state["page"] = "Country Explorer"
    st.session_state["profile_country"] = iso
    st.session_state["profile_year"] = int(year)


def map_export_table(filtered, key):
    """Export exactly the map-filtered rows, including blank indicator values."""
    name, unit, *_ = INDICATORS[key]
    table = filtered[["country_name", "iso3", "region_name", "year", key]].sort_values("country_name").copy()
    table["Indicator status"] = np.where(table[key].notna(), "Available", "Unavailable")
    return table.rename(columns={"country_name": "Country", "iso3": "ISO3", "region_name": "Region",
                                 "year": "Year", key: f"{name} ({unit})"})


def global_explorer(data):
    years = sorted(data["year"].unique().tolist())
    gdp_max = max(1000, math.ceil(data["gdp_per_capita"].max()/1000)*1000)
    defaults = {"map_year": years[-1], "map_indicator": "preterm_pct", "map_region": "All regions",
                "map_gdp": (0, gdp_max), "map_uhc": (0, 100)}
    def reset():
        st.session_state.update(defaults)
        st.session_state["map_revision"] = st.session_state.get("map_revision", 0) + 1
    for k,v in defaults.items():
        if k not in st.session_state and k not in ("map_gdp", "map_uhc"):
            st.session_state[k] = v
    st.sidebar.header("Map filters")
    st.sidebar.caption("These controls affect the map, its counts and its data table only.")
    year = st.sidebar.select_slider("Year", options=years, key="map_year")
    key = st.sidebar.selectbox("Map indicator", list(INDICATORS), format_func=label, key="map_indicator")
    region = st.sidebar.selectbox("Geographical region", ["All regions"]+sorted(data["region_name"].unique()), key="map_region")
    gdp = st.sidebar.slider("GDP per capita (PPP)", 0, gdp_max, value=(0, gdp_max), step=1000, key="map_gdp", help="Constant 2021 international dollars")
    uhc = st.sidebar.slider("Healthcare coverage (UHC index)", 0, 100, value=(0, 100), key="map_uhc")
    st.sidebar.button("Reset map filters", on_click=reset, width="stretch")
    st.sidebar.caption("Missing socioeconomic values are kept when their range is unrestricted.")
    annual = data.loc[data["year"].eq(year)]
    filtered = filter_data(data, year, region, gdp, uhc, gdp_max)
    available = filtered.dropna(subset=[key])
    name, unit, source, definition, interpretation, _ = INDICATORS[key]
    page_intro("Global Explorer", "Select a year and indicator in the sidebar. Optionally narrow the view by region, GDP (economic output per person) or healthcare coverage. Reset restores the full selection.", "Select stillbirth rate and compare the map in 2010 and 2020.")
    st.caption("The first count includes every matching country or area; the second counts only those with a recorded value for the selected indicator.")
    a,b,c = st.columns(3)
    a.metric("Countries matching filters", filtered["iso3"].nunique())
    b.metric("With indicator data", available["iso3"].nunique())
    c.metric("Year", str(year))
    active = [region if region != "All regions" else "All regions"]
    if tuple(gdp) != (0,gdp_max): active.append(f"GDP {gdp[0]:,}–{gdp[1]:,} int. $")
    if tuple(uhc) != (0,100): active.append(f"UHC {uhc[0]}–{uhc[1]}")
    st.caption("Active map filters: " + " · ".join(active))
    st.subheader(f"{name} · {year}")
    st.write(f"{definition} {interpretation}")
    st.caption(f"Unit: {unit}. Source: {source}.")
    st.markdown("**How to read the map:** Each colored country represents its value in the selected year. Match the color to the legend below the map; it is not a ranking or a prediction. The color scale stays fixed across years and filters for this indicator.")
    if filtered.empty:
        st.warning("No countries match the filters. Expand the ranges or reset the filters.")
    elif available.empty:
        st.warning("No matching country has a value for this indicator.")
    fig = make_map(data, annual, filtered, key)
    event = warm_chart(fig, width="stretch", on_select="rerun", selection_mode="points",
        key=f"global_map_{st.session_state.get('map_revision',0)}_{year}_{key}_{region}_{tuple(gdp)}_{tuple(uhc)}",
        config={"scrollZoom":False,"displaylogo":False})
    st.caption("Hover over a country for its value. Gray = excluded by filters; purple-gray = indicator unavailable; pale land = outside dataset or unmapped. Some small territories may not have map geometry.")
    # Map selection support varies by Plotly trace/browser. Always offer a searchable fallback.
    choices = dict(zip(filtered["iso3"], filtered["country_name"]))
    points = event.selection.points if event is not None else []
    picked = None
    if points:
        p = points[-1]
        custom = p.get("customdata")
        picked = p.get("location") or (custom[0] if isinstance(custom,(list,tuple)) and custom else None)
    if picked in choices:
        st.button(f"Open profile: {choices[picked]}", on_click=open_profile, args=(picked,year))
    with st.expander("Open a country profile from this map"):
        if choices:
            selected = st.selectbox("Search countries matching the map filters", [None]+sorted(choices,key=choices.get),
                format_func=lambda x: "Choose a country" if x is None else choices.get(x, x), key="map_profile_lookup")
            st.button("Open country profile", disabled=selected not in choices, on_click=open_profile, args=(selected,year))
        else:
            st.write("No countries match the current map filters.")
    table = map_export_table(filtered, key)
    with st.expander("View underlying map data"):
        st.dataframe(table, hide_index=True, width="stretch")
    st.download_button("Download displayed map data (CSV)",
        data=table.to_csv(index=False).encode("utf-8-sig"),
        file_name=f"global_map_{year}_{key}.csv", mime="text/csv",
        key="global_map_csv", disabled=table.empty)
    st.caption("The CSV contains only countries matching the current filters, the selected year and indicator, and their region and country code. Missing indicator values remain blank and are marked Unavailable.")


def make_country_map(iso, name, zoom=True):
    """Highlight the selected country and fit the map to its boundary."""
    fig = go.Figure(go.Choropleth(
        locations=[iso], locationmode="ISO-3", z=[1],
        text=[name], colorscale=[[0, "#168477"], [1, "#168477"]],
        zmin=0, zmax=1, showscale=False,
        marker_line_color="#075E54", marker_line_width=1.5,
        hovertemplate="%{text}<extra></extra>"
    ))
    fig.update_geos(
        projection_type="natural earth",
        fitbounds="locations" if zoom else False,
        resolution=50,
        showframe=False, showcoastlines=True, coastlinecolor="#AAA79F",
        showcountries=True, countrycolor="#AAA79F",
        showland=True, landcolor="#EDEBE5",
        showocean=True, oceancolor="#F2F4F2",
        bgcolor="rgba(0,0,0,0)"
    )
    if not zoom:
        fig.update_geos(center=dict(lon=0, lat=10), projection_scale=1)
    fig.update_layout(height=420, margin=dict(l=0, r=0, t=0, b=0),
                      paper_bgcolor="rgba(0,0,0,0)", showlegend=False)
    return fig


def country_explorer(data):
    page_intro("Country Explorer", "Search for a country in the sidebar and choose a profile year. Review its location, eight indicators and historical chart. The map filters from other pages do not apply here.", "Choose Bangladesh and examine its preterm birth rate, readiness and healthcare coverage in 2020.")
    names = data.drop_duplicates("iso3").set_index("iso3")["country_name"].to_dict()
    options = sorted(names,key=names.get)
    years = sorted(data["year"].unique().tolist())
    if st.session_state.get("profile_country") not in names:
        st.session_state["profile_country"] = "BGD" if "BGD" in names else options[0]
    if st.session_state.get("profile_year") not in years:
        st.session_state["profile_year"] = years[-1]
    st.sidebar.header("Country profile controls")
    iso = st.sidebar.selectbox("Search for a country", options, format_func=names.get, key="profile_country")
    year = st.sidebar.select_slider("Profile year", options=years, key="profile_year")
    rows = data.loc[data["iso3"].eq(iso)&data["year"].eq(year)]
    st.subheader(f"{names[iso]} · {year}")
    st.markdown("### Country location")
    st.write("This locator map shows where the country is, not its health or climate conditions. Turn zoom on for a close view or off for global context.")
    zoom = st.toggle("Zoom to selected country", value=True, key="profile_map_zoom")
    fig = make_country_map(iso, names[iso], zoom)
    warm_chart(fig, width="stretch", key=f"profile_map_{iso}_{zoom}",
                    config={"scrollZoom": False, "displaylogo": False})
    st.caption("Teal highlights the selected country, not an indicator value. "
               "Turn off the zoom to see its position in the world. "
               "Some small countries or territories may lack map geometry.")
    if rows.empty:
        st.warning("No record exists for this country and year.")
        return
    row = rows.iloc[0]
    st.caption(f"{row['region_name']} | ISO-3: {iso}")
    for heading, keys in [("Reproductive health", ["preterm_pct","stillbirth_per1000"]),
        ("Climate conditions", ["temp_anomaly","temp_anomaly_5yr","vulnerability","readiness"]),
        ("Socioeconomic conditions", ["gdp_per_capita","uhc_index"])]:
        st.markdown(f"### {heading}")
        with st.container(border=True):
            # Two columns prevent long metric labels being clipped.
            for start in range(0,len(keys),2):
                cols = st.columns(2)
                for col,k in zip(cols,keys[start:start+2]):
                    _, unit, source, definition, interpretation, _ = INDICATORS[k]
                    col.metric(label(k), format_value(k,row[k]), help=f"{definition}\n\nUnit: {unit}. {interpretation}\n\nSource: {source}")
                    col.caption(f"{unit} · {definition} {interpretation}")
    if pd.notna(row.get("preterm_modelled")) and row.get("preterm_modelled")==1:
        st.info("The preterm estimate is modelled without national input data; interpret it with additional caution.")
    st.caption("N/A indicates an unavailable value. Indicator tooltips explain units, sources and interpretation.")
    st.divider()
    render_history(data, [iso], names, year, "profile_history")


def relationship_statistics(filtered, x_key, y_key):
    """Return finite paired observations and a descriptive, unadjusted linear fit."""
    pairs = filtered.copy()
    for key in (x_key, y_key):
        pairs[key] = pd.to_numeric(pairs[key], errors="coerce")
    pairs = pairs.loc[np.isfinite(pairs[x_key]) & np.isfinite(pairs[y_key])].copy()
    if len(pairs) < 3 or pairs[x_key].nunique() < 2 or pairs[y_key].nunique() < 2:
        return pairs, None
    return pairs, linregress(pairs[x_key], pairs[y_key])


def axis_label(key):
    return f"{label(key)} ({INDICATORS[key][1]})"


def make_relationship_plot(pairs, x_key, y_key, fit, show_line, color_by_region):
    region_colors = {
        "East Asia & Pacific": "#168477", "Europe & Central Asia": "#5276B5",
        "Latin America & Caribbean": "#D79436", "Middle East & North Africa": "#A85D99",
        "North America": "#7957A8", "South Asia": "#C95750",
        "Sub-Saharan Africa": "#708C42", "Unknown region": "#85919C",
    }
    fig = px.scatter(pairs, x=x_key, y=y_key,
        color="region_name" if color_by_region else None,
        color_discrete_map=region_colors, color_discrete_sequence=["#168477"],
        hover_name="country_name", hover_data={"iso3":False, "year":True,
            "region_name":True, x_key:":,.3f", y_key:":,.3f"},
        labels={x_key:axis_label(x_key), y_key:axis_label(y_key), "region_name":"Region", "year":"Year"})
    fig.update_traces(marker=dict(size=9, opacity=0.8, line=dict(width=0.6,color="#F5F5F5")))
    if show_line and fit is not None:
        xs = np.array([pairs[x_key].min(), pairs[x_key].max()])
        fig.add_trace(go.Scatter(x=xs,y=fit.intercept+fit.slope*xs,mode="lines",
            name="Overall linear fit",line=dict(color="#D97739",width=2.5,dash="dash"),
            hoverinfo="skip"))
    fig.update_layout(height=520, margin=dict(l=10,r=10,t=20,b=20),
        legend=dict(orientation="h",yanchor="top",y=-0.22,x=0),
        xaxis_title=axis_label(x_key),yaxis_title=axis_label(y_key))
    return fig


def relationship_explorer(data):
    page_intro("Relationship Explorer", "Choose an indicator for the horizontal (X) axis and another for the vertical (Y) axis. Select a year and optionally filter countries in the sidebar. Each dot represents one country or area, not an individual person.", "Compare healthcare coverage with stillbirth rate, then choose a region to see whether the pattern changes.")
    years = sorted(data["year"].unique().tolist())
    gdp_max = max(1000, math.ceil(data["gdp_per_capita"].max()/1000)*1000)
    defaults = {"rel_year":years[-1], "rel_region":"All regions", "rel_gdp":(0,gdp_max),
                "rel_uhc":(0,100), "rel_x":"vulnerability", "rel_y":"preterm_pct",
                "rel_line":True, "rel_color":True}
    def reset():
        st.session_state.update(defaults)
    for k,v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v
    st.sidebar.header("Relationship filters")
    st.sidebar.caption("These filters apply only to the scatter plot, its statistics and its data table.")
    year = st.sidebar.select_slider("Year",options=years,key="rel_year")
    region = st.sidebar.selectbox("Geographical region",["All regions"]+sorted(data["region_name"].unique()),key="rel_region")
    gdp = st.sidebar.slider("GDP per capita (PPP)",0,gdp_max,step=1000,key="rel_gdp",help="Constant 2021 international dollars")
    uhc = st.sidebar.slider("Healthcare coverage (UHC index)",0,100,key="rel_uhc")
    st.sidebar.button("Reset relationship explorer",on_click=reset,width="stretch")
    st.sidebar.caption("Missing socioeconomic values are retained when their range is unrestricted.")

    a,b = st.columns(2)
    x_key = a.selectbox("Horizontal (X) axis · first indicator",list(INDICATORS),format_func=label,key="rel_x")
    y_key = b.selectbox("Vertical (Y) axis · second indicator",list(INDICATORS),format_func=label,key="rel_y")
    with st.expander("Understand the selected indicators", expanded=True):
        for key in dict.fromkeys([x_key,y_key]):
            name,unit,source,definition,interpretation,_ = INDICATORS[key]
            st.markdown(f"**{name}**")
            st.write(definition)
            st.caption(f"Unit: {unit}. Source: {source}.")
            st.write(interpretation)
    if x_key == y_key:
        st.info("Choose two different indicators to explore a meaningful relationship.")
        return
    filtered = filter_data(data,year,region,gdp,uhc,gdp_max)
    pairs,fit = relationship_statistics(filtered,x_key,y_key)
    active = [str(year),region]
    if tuple(gdp) != (0,gdp_max): active.append(f"GDP {gdp[0]:,}–{gdp[1]:,} int. $")
    if tuple(uhc) != (0,100): active.append(f"UHC {uhc[0]}–{uhc[1]}")
    st.caption("Active relationship filters: " + " · ".join(active))
    a,b,c = st.columns(3)
    a.metric("Countries with paired data",len(pairs))
    b.metric("Pearson correlation (r)",f"{fit.rvalue:+.3f}" if fit is not None else "N/A",help="Pearson r measures linear association from −1 to +1, not causation.")
    c.metric("Linear fit (R²)",f"{fit.rvalue**2:.3f}" if fit is not None else "N/A",help="In-sample descriptive fit for this scatter plot, not cross-validated ML performance.")
    st.caption(f"{len(filtered)-len(pairs)} of {len(filtered)} matching country-year records excluded because one or both selected indicators are missing or non-finite.")
    st.markdown("**Reading the statistics:** Pearson correlation (r) ranges from −1 (opposite directions) to +1 (same direction); values near zero indicate little linear association. R² measures how much of the variation in the vertical indicator is described by the fitted straight line in this selection. It is not a test of predictive performance on unseen countries.")
    if pairs.empty:
        st.warning("No countries have both selected indicators under these filters. Try expanding the ranges or changing the indicators.")
        return
    a,b = st.columns(2)
    show_line = a.checkbox("Show overall linear trendline",key="rel_line")
    color_by_region = b.checkbox("Color countries by region",key="rel_color")
    st.subheader("Scatter plot · how the two indicators vary together")
    st.write("Dots farther right have higher X values; dots higher up have higher Y values. Colors identify regions when enabled. The optional dashed line summarizes the overall straight-line pattern, not a causal effect.")
    warm_chart(make_relationship_plot(pairs,x_key,y_key,fit,show_line,color_by_region),width="stretch",
        config={"scrollZoom":False,"displaylogo":False})
    st.caption("Hover over a point to identify the country and its values. The dashed trendline, when enabled, is fitted to all displayed countries together.")
    with st.container(border=True):
        st.markdown("#### What does this relationship mean?")
        if fit is None:
            st.write("A correlation and trendline require at least three paired observations and variation in both indicators. The available points are shown without a fitted line.")
        else:
            r = float(fit.rvalue)
            strength = "very weak" if abs(r)<0.2 else "weak" if abs(r)<0.4 else "moderate" if abs(r)<0.6 else "strong" if abs(r)<0.8 else "very strong"
            direction = "positive" if r>0 else "negative" if r<0 else "zero"
            if abs(r)<0.0005:
                st.write(f"There is essentially no linear association between {label(x_key).lower()} and {label(y_key).lower()} in this selection.")
            else:
                st.write(f"There is a {strength} {direction} linear association (r = {r:+.3f}) in this selection. Countries with higher {label(x_key).lower()} tend to have {'higher' if r>0 else 'lower'} {label(y_key).lower()}.")
            st.caption("Strength labels are descriptive conventions, not scientific thresholds. Nonlinear relationships may not be captured by Pearson correlation.")
        st.write("This is an unweighted, unadjusted comparison of country-level values for one year. Filtering by GDP or healthcare does not replace a multiple regression that controls for these variables. Association does not imply causation.")
        if "vulnerability" in (x_key,y_key) or "readiness" in (x_key,y_key):
            st.caption("ND-GAIN indices incorporate structural factors, so they should not be interpreted as direct measures of temperature exposure.")
        if "preterm_pct" in (x_key,y_key):
            st.caption("Some preterm birth rates are model-based estimates without national input data.")
    with st.expander("View underlying scatter plot data"):
        table = pairs[["country_name","region_name","year",x_key,y_key]].sort_values("country_name")
        table = table.rename(columns={"country_name":"Country","region_name":"Region","year":"Year",x_key:axis_label(x_key),y_key:axis_label(y_key)})
        st.dataframe(table,hide_index=True,width="stretch")
        st.download_button("Download displayed data (CSV)",table.to_csv(index=False).encode("utf-8"),file_name=f"relationships_{year}_{x_key}_{y_key}.csv",mime="text/csv")


# Historical trends and country comparison
COMPARISON_COLORS = ["#168477", "#D97739"]


def history_data(data, codes, key):
    """Keep the full study-year grid, including missing values (visible gaps)."""
    years = sorted(data["year"].unique().tolist())
    grid = pd.MultiIndex.from_product([codes, years], names=["iso3", "year"])
    values = data.loc[data["iso3"].isin(codes), ["iso3", "year", key]]
    return values.set_index(["iso3", "year"]).reindex(grid).reset_index()


def make_history_plot(history, codes, names, key, selected_year):
    fig = go.Figure()
    for i, iso in enumerate(codes):
        rows = history.loc[history["iso3"].eq(iso)].sort_values("year")
        fig.add_trace(go.Scatter(
            x=rows["year"], y=rows[key], mode="lines+markers",
            name=names[iso], connectgaps=False,
            line=dict(color=COMPARISON_COLORS[i % len(COMPARISON_COLORS)], width=3),
            marker=dict(size=7),
            hovertemplate=f"{names[iso]}<br>Year: %{{x}}<br>{label(key)}: %{{y:,.3f}}<extra></extra>"
        ))
    fig.add_vline(x=selected_year, line_dash="dot", line_color="#87939E", line_width=1.5)
    fig.update_layout(height=400, margin=dict(l=10,r=10,t=20,b=25),
                      xaxis_title="Year", yaxis_title=axis_label(key),
                      legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0))
    fig.update_xaxes(dtick=1, tickformat="d")
    return fig


def render_history(data, codes, names, selected_year, prefix):
    st.subheader("Historical trends · 2010–2020")
    st.write("Choose one indicator to see how it changed over time. The dotted vertical line marks the selected profile or comparison year.")
    key = st.selectbox("Historical indicator", list(INDICATORS), format_func=label,
                       key=f"{prefix}_indicator")
    name, unit, source, definition, interpretation, _ = INDICATORS[key]
    st.write(f"**{name}:** {definition} {interpretation}")
    st.caption(f"Unit: {unit}. Source: {source}.")
    st.write("The horizontal axis is calendar year and the vertical axis is the indicator's value. Each line follows one country. A rising line means the value increased, which is not always an improvement. Hover over a point for the exact year and value.")
    history = history_data(data, codes, key)
    if history[key].notna().any():
        warm_chart(make_history_plot(history, codes, names, key, selected_year),
                        width="stretch", key=f"{prefix}_plot_{'_'.join(codes)}_{key}_{selected_year}",
                        config={"scrollZoom":False,"displaylogo":False})
    else:
        st.warning("No historical observations are available for this indicator and selection.")
    first, last = int(history["year"].min()), int(history["year"].max())
    summary = []
    for iso in codes:
        values = history.loc[history["iso3"].eq(iso)].set_index("year")[key]
        a,b = values.loc[first],values.loc[last]
        if pd.isna(a) or pd.isna(b):
            change = "N/A"
        else:
            suffix = " pp" if key == "preterm_pct" else "°C" if key.startswith("temp_anomaly") else " int. $" if key == "gdp_per_capita" else ""
            decimals = 0 if key == "gdp_per_capita" else 3 if key in ("readiness", "vulnerability") else 2
            change = f"{b-a:+,.{decimals}f}{suffix}"
        summary.append({"Country":names[iso],str(first):format_value(key,a),
                        str(last):format_value(key,b),"Change (original units)":change,
                        "Years with data":int(values.notna().sum())})
    st.dataframe(pd.DataFrame(summary), hide_index=True, width="stretch")
    st.caption(f"Unit: {INDICATORS[key][1]}. Changes are end minus start, not relative percentage changes. For preterm birth rates, pp means percentage points. Gaps indicate unavailable values; the chart does not fill them.")
    if key == "preterm_pct":
        st.caption("Some preterm birth rates are model-based estimates without national input data.")
    with st.expander("View or download historical data"):
        table = history.assign(Country=history["iso3"].map(names))[["Country", "year", key]].rename(columns={"year":"Year",key:axis_label(key)})
        st.dataframe(table,hide_index=True,width="stretch")
        st.download_button("Download historical data (CSV)",table.to_csv(index=False).encode("utf-8"),
                           file_name=f"history_{'_'.join(codes)}_{key}.csv",mime="text/csv",key=f"{prefix}_download")


def comparison_table(data, codes, names, year):
    rows = data.loc[data["year"].eq(year)].set_index("iso3").reindex(codes)
    records = []
    for group, keys in [("Reproductive health",["preterm_pct","stillbirth_per1000"]),
                        ("Climate conditions",["temp_anomaly","temp_anomaly_5yr","vulnerability","readiness"]),
                        ("Socioeconomic conditions",["gdp_per_capita","uhc_index"])]:
        for key in keys:
            records.append({"Category":group,"Indicator":label(key),"Unit":INDICATORS[key][1],
                            **{names[iso]:format_value(key,rows.loc[iso,key]) for iso in codes}})
    return pd.DataFrame(records)


def country_comparison(data):
    page_intro("Country Comparison", "Choose two different countries and a common year in the sidebar. Compare their indicator values in the table, then select an indicator in the historical section to compare their trajectories. Other pages' filters do not apply.", "Compare Bangladesh and Japan in 2020 to explore how similar warming can coexist with different health outcomes.")
    names = data.drop_duplicates("iso3").set_index("iso3")["country_name"].to_dict()
    options = sorted(names,key=names.get)
    years = sorted(data["year"].unique().tolist())
    defaults = {"compare_a":"BGD" if "BGD" in names else options[0],
                "compare_b":"JPN" if "JPN" in names else options[-1],
                "compare_year":years[-1]}
    def reset():
        st.session_state.update(defaults)
        st.session_state["compare_history_indicator"] = "preterm_pct"
    for k,v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v
    st.sidebar.header("Comparison controls")
    a = st.sidebar.selectbox("Country A", options, format_func=names.get, key="compare_a")
    b = st.sidebar.selectbox("Country B", options, format_func=names.get, key="compare_b")
    year = st.sidebar.select_slider("Comparison year", options=years, key="compare_year")
    st.sidebar.button("Reset comparison", on_click=reset, width="stretch")
    if a == b:
        st.info("Choose two different countries to compare.")
        return
    codes = [a,b]
    st.subheader(f"{names[a]} vs. {names[b]} · {year}")
    if set(codes) == {"BGD","JPN"} and year == 2020:
        st.info("Featured team comparison: Bangladesh and Japan experienced similar five-year temperature anomalies in 2020, but had different pregnancy outcomes and adaptation readiness. This comparison illustrates disparities; it does not establish their causes.")
    cols = st.columns(2)
    for col,iso in zip(cols,codes):
        col.markdown(f"**{names[iso]}**")
        warm_chart(make_country_map(iso,names[iso],True), target=col, width="stretch",
                         key=f"comparison_map_{iso}",config={"scrollZoom":False,"displaylogo":False})
    st.caption("Teal indicates country location only. Some small territories may lack map geometry.")
    st.subheader("Side-by-side indicators")
    st.write("Each row compares the same indicator in both countries using the same unit. The three categories describe pregnancy outcomes, climate conditions and economic or healthcare context.")
    st.dataframe(comparison_table(data,codes,names,year),hide_index=True,width="stretch")
    rows = data.loc[data["year"].eq(year)].set_index("iso3").reindex(codes)
    st.caption("N/A indicates missing data. Each indicator uses its own measurement unit; values across different indicators are not directly comparable.")
    for iso in codes:
        if "preterm_modelled" in rows.columns and pd.notna(rows.loc[iso,"preterm_modelled"]) and rows.loc[iso,"preterm_modelled"] == 1:
            st.caption(f"{names[iso]}: the preterm estimate is modelled without national input data.")
    with st.expander("Understand the comparison indicators", expanded=True):
        for key,(name,unit,source,definition,interpretation,_) in INDICATORS.items():
            st.markdown(f"**{name}** — {unit}")
            st.write(definition + " " + interpretation)
            st.caption(f"Source: {source}.")
    st.divider()
    render_history(data,codes,names,year,"compare_history")
    st.caption("Country-level differences reflect multiple factors and should not be interpreted as causal effects of climate change.")



# Priority screening uses the original health and climate inputs, not imputed ML data.
PRIORITY_COLORS = {
    "Higher warming / higher burden": "#C95549",
    "Higher warming / lower burden": "#DDA85B",
    "Lower warming / higher burden": "#637DB7",
    "Lower warming / lower burden": "#4B9C8B",
    "Insufficient data": "#9386B4",
}


@st.cache_data
def load_priority_data():
    keys = ["iso3", "year"]
    priority = pd.read_csv(PROJECT_DIR / "data/raw data/climate_health_priority.csv")
    health = pd.read_csv(PROJECT_DIR / "data/reproductive_clean/repro_health_clean.csv")
    climate = pd.read_csv(PROJECT_DIR / "data/raw data/climate.csv")
    return (priority.merge(health[keys + ["preterm_pct", "stillbirth_per1000"]],
                           on=keys, how="left", validate="one_to_one")
                    .merge(climate[keys + ["temp_anomaly_5yr", "readiness"]],
                           on=keys, how="left", validate="one_to_one"))


def priority_view(data, priority, year, tag):
    rows = priority.loc[priority["year"].eq(year)].copy()
    regions = data.loc[data["year"].eq(year), ["iso3", "region_name"]]
    rows = rows.merge(regions, on="iso3", how="left", validate="one_to_one")
    rows["region_name"] = rows["region_name"].fillna("Unknown region")
    rows["category"] = rows[f"{tag}_category"].fillna("Insufficient data")
    rows["screening"] = (rows[f"{tag}_screening_flag"].astype(str).str.lower()
                         .map({"true": "Flagged", "false": "Not flagged"})
                         .fillna("Unknown"))
    return rows


def make_priority_map(rows, health_key):
    fig = go.Figure()
    for category, color in PRIORITY_COLORS.items():
        subset = rows.loc[rows["category"].eq(category)]
        if subset.empty:
            continue
        details = [[format_value("temp_anomaly_5yr", a), format_value(health_key, b),
                    format_value("readiness", c), d]
                   for a,b,c,d in zip(subset["temp_anomaly_5yr"], subset[health_key],
                                      subset["readiness"], subset["screening"])]
        fig.add_trace(go.Choropleth(locations=subset["iso3"], locationmode="ISO-3",
            z=[0]*len(subset), zmin=0, zmax=1, colorscale=[[0,color],[1,color]],
            showscale=False, showlegend=True, name=category,
            text=subset["country_name"], customdata=details,
            marker_line_color="#F7F8FA", marker_line_width=0.5,
            hovertemplate="%{text}<br>"+category+"<br>Five-year anomaly: %{customdata[0]}<br>"+
                label(health_key)+": %{customdata[1]}<br>Readiness: %{customdata[2]}<br>Screening: %{customdata[3]}<extra></extra>"))
    fig.update_geos(projection_type="natural earth", center=dict(lon=0,lat=10),
        lataxis_range=[-60,85], lonaxis_range=[-180,180], showframe=False,
        showcountries=True, countrycolor="#AAA79F", showcoastlines=False,
        showland=True, landcolor="#EDEBE5", showocean=True, oceancolor="#F2F4F2",
        bgcolor="rgba(0,0,0,0)")
    fig.update_layout(height=510, margin=dict(l=0,r=0,t=10,b=80),
        paper_bgcolor="rgba(0,0,0,0)", legend=dict(orientation="h",y=-0.08,x=0))
    return fig


def priority_explorer(data):
    page_intro("Priority Countries", "Choose a year and a pregnancy outcome (preterm birth or stillbirth) in the sidebar. Explore the colored map and country table. Filter to Flagged to find countries meeting all three screening conditions.", "Select stillbirth rate, 2020 and Flagged to explore countries that may warrant closer investigation.")
    st.markdown("**What is a priority country?** In this study, a priority country is one that may need closer public health and climate adaptation assessment because three conditions overlap:")
    st.markdown("- **Higher warming:** a five-year temperature anomaly at or above the annual median.\n- **Higher reproductive health burden:** a preterm birth or stillbirth rate at or above the annual median, depending on the selected outcome.\n- **Lower adaptation readiness:** a readiness score below the annual median, suggesting more limited capacity to respond to climate change.")
    st.caption("The median is the middle value across countries with available data for that year. A screening flag is a starting point for further investigation, not proof that warming causes adverse pregnancy outcomes, an official priority designation, or a medical risk prediction.")
    try:
        priority = load_priority_data()
    except (OSError, ValueError, KeyError) as exc:
        st.error(f"Could not load priority analysis files: {exc}")
        return
    years = sorted(priority["year"].unique().tolist())
    regions = ["All regions"] + sorted(data["region_name"].unique().tolist())
    defaults = {"priority_year":years[-1], "priority_outcome":"preterm", "priority_region":"All regions",
                "priority_category":"All categories", "priority_flag":"All screening statuses"}
    def reset():
        st.session_state.update(defaults)
    for k,v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v
    st.sidebar.header("Priority screening filters")
    st.sidebar.caption("Filters change the displayed countries, not the annual median thresholds.")
    year = st.sidebar.select_slider("Year", options=years, key="priority_year")
    tag = st.sidebar.radio("Health outcome", ["preterm","stillbirth"],
        format_func=lambda x: "Preterm birth rate" if x=="preterm" else "Stillbirth rate",key="priority_outcome")
    region = st.sidebar.selectbox("Geographical region", regions, key="priority_region")
    category = st.sidebar.selectbox("Priority category", ["All categories", *PRIORITY_COLORS], key="priority_category")
    flag = st.sidebar.selectbox("Screening status", ["All screening statuses","Flagged","Not flagged","Unknown"], key="priority_flag")
    st.sidebar.button("Reset priority filters",on_click=reset,width="stretch")
    health_key = "preterm_pct" if tag=="preterm" else "stillbirth_per1000"
    rows = priority_view(data, priority, year, tag)
    st.subheader(f"{label(health_key)} · {year}")
    indicator_guide(["temp_anomaly_5yr", health_key, "readiness"], heading="What do warming, health burden and readiness measure?")
    with st.expander("How are priority countries identified?", expanded=True):
        st.write("The thresholds below are the annual medians used to classify countries. A screening flag requires all three conditions described above. Missing data can result in an unknown screening status.")
        med = st.columns(3)
        for col, suffix, key, title in zip(med,["temp_median","health_median","readiness_median"],
                ["temp_anomaly_5yr",health_key,"readiness"],["Warming threshold","Health threshold","Readiness threshold"]):
            values = rows[f"{tag}_{suffix}"].dropna()
            col.metric(title, format_value(key,values.iloc[0]) if len(values) else "N/A")
        st.caption("Relative annual screening thresholds from climate_health_priority.csv; they are not clinical or policy cutoffs. The thresholds stay unchanged when filters are applied. Original cleaned health and climate observations are used here rather than any later ML imputations.")
    selected = rows.copy()
    if region != "All regions":
        selected = selected.loc[selected["region_name"].eq(region)]
    if category != "All categories":
        selected = selected.loc[selected["category"].eq(category)]
    if flag != "All screening statuses":
        selected = selected.loc[selected["screening"].eq(flag)]
    st.caption(f"Active filters: {region} · {category} · {flag}")
    cols = st.columns(4)
    cols[0].metric("Matching countries / areas",len(selected))
    cols[1].metric("Classified",int(selected["category"].ne("Insufficient data").sum()))
    cols[2].metric("Screening flags",int(selected["screening"].eq("Flagged").sum()))
    cols[3].metric("Unknown screening",int(selected["screening"].eq("Unknown").sum()))
    if selected.empty:
        st.warning("No countries match these filters. Reset or broaden your selection.")
        return
    st.subheader("Map · where warming and adverse outcomes overlap")
    st.markdown("**How to read the colors:** Red = higher warming and higher health burden; gold = higher warming and lower burden; blue = lower warming and higher burden; teal = lower warming and lower burden; purple = insufficient data. All categories are relative to the selected year's thresholds. Red does not by itself mean flagged; readiness is the additional condition.")
    warm_chart(make_priority_map(selected,health_key), width="stretch",key=f"priority_map_{tag}_{year}",config={"scrollZoom":False,"displaylogo":False})
    st.caption("Colors show the four relative burden categories, not causal effects or absolute risk. Gray land may be outside the dataset or excluded by filters; purple denotes insufficient classification data. Some small territories may lack map geometry.")
    counts = selected["category"].value_counts().reindex(list(PRIORITY_COLORS),fill_value=0)
    fig = go.Figure(go.Bar(x=counts.values,y=counts.index,orientation="h",marker_color=list(PRIORITY_COLORS.values()),text=counts.values,textposition="auto"))
    fig.update_layout(height=300,margin=dict(l=0,r=20,t=10,b=10),xaxis_title="Countries / areas",yaxis=dict(autorange="reversed"))
    st.subheader("Classification breakdown")
    st.write("Each horizontal bar counts countries or areas in one map category under the current filters. Longer bars mean more countries, not greater severity. The screening flag count above is a separate measure.")
    warm_chart(fig,width="stretch",key="priority_counts",config={"displaylogo":False})
    st.subheader("Explore the underlying countries")
    st.write("Inspect individual indicator values, category and screening status. Flagged means all three conditions are met; Not flagged means they are not all met; Unknown means screening could not be determined from the available data. Download this selection for further investigation.")
    display = selected[["iso3","country_name","region_name","temp_anomaly_5yr",health_key,"readiness","category","screening"]].copy()
    display = display.sort_values(["screening","country_name"])
    display = display.rename(columns={"iso3":"ISO3","country_name":"Country","region_name":"Region", "temp_anomaly_5yr":"Five-year anomaly (°C)",health_key:axis_label(health_key),"readiness":"Readiness (0–1)","category":"Category","screening":"Screening status"})
    st.dataframe(display,hide_index=True,width="stretch")
    st.download_button("Download selected priority data",display.to_csv(index=False).encode("utf-8"),file_name=f"priority_{tag}_{year}.csv",mime="text/csv")
    st.caption("Source: climate_health_eda.ipynb and climate_health_priority.csv. These classifications are descriptive, and should be combined with local evidence before making public health decisions.")


# Reported notebook outputs, transcribed at the precision shown in saved cells.
# Sources: Reproductive_Health_Analysis-4.ipynb (cells 18, 20, 24, 26),
# initial ML regressions.ipynb (cells 0, 2). Model evaluations read from CSV.
RESEARCH_COEFFICIENTS = [('preterm_pct', 'temp_anomaly', -0.18, -0.344, -0.016, 0.031), ('preterm_pct', 'vulnerability', 0.5479, 0.141, 0.955, 0.008), ('preterm_pct', 'log_gdp_per_capita', 0.3026, -0.151, 0.757, 0.192), ('preterm_pct', 'uhc_index', -0.483, -0.95, -0.016, 0.043), ('stillbirth_per1000', 'temp_anomaly', -0.0695, -0.436, 0.297, 0.71), ('stillbirth_per1000', 'vulnerability', 1.0446, 0.02, 2.069, 0.046), ('stillbirth_per1000', 'log_gdp_per_capita', -1.6965, -2.627, -0.766, 0.0), ('stillbirth_per1000', 'uhc_index', -4.8939, -6.005, -3.783, 0.0)]
RESEARCH_IMPORTANCE = [('preterm_pct', 'log_pop_density', 24.68), ('preterm_pct', 'sanitation_access', 18.94), ('preterm_pct', 'log_physio_density', 9.54), ('preterm_pct', 'vulnerability', 6.77), ('preterm_pct', 'log_health_expenditure', 6.11), ('preterm_pct', 'urbanization_pct', 5.970000000000001), ('preterm_pct', 'readiness', 5.34), ('preterm_pct', 'fertility_rate', 5.13), ('preterm_pct', 'female_education', 4.97), ('preterm_pct', 'skilled_birth_attendants', 4.02), ('preterm_pct', 'log_gdp_per_capita', 3.3300000000000005), ('preterm_pct', 'life_expectancy', 3.18), ('preterm_pct', 'uhc_index', 0.97), ('preterm_pct', 'temp_anomaly_5yr', 0.8500000000000001), ('preterm_pct', 'temp_anomaly', 0.2), ('stillbirth_per1000', 'uhc_index', 68.42), ('stillbirth_per1000', 'life_expectancy', 11.17), ('stillbirth_per1000', 'skilled_birth_attendants', 5.47), ('stillbirth_per1000', 'log_physio_density', 2.3800000000000003), ('stillbirth_per1000', 'vulnerability', 2.17), ('stillbirth_per1000', 'readiness', 1.67), ('stillbirth_per1000', 'log_gdp_per_capita', 1.59), ('stillbirth_per1000', 'sanitation_access', 1.49), ('stillbirth_per1000', 'log_pop_density', 1.3599999999999999), ('stillbirth_per1000', 'female_education', 1.35), ('stillbirth_per1000', 'log_health_expenditure', 1.28), ('stillbirth_per1000', 'urbanization_pct', 0.74), ('stillbirth_per1000', 'fertility_rate', 0.63), ('stillbirth_per1000', 'temp_anomaly_5yr', 0.22999999999999998), ('stillbirth_per1000', 'temp_anomaly', 0.05)]

RESEARCH_LABELS = {
    **{key: value[0] for key, value in INDICATORS.items()},
    'log_gdp_per_capita':'Log GDP per capita', 'log_pop_density':'Log population density',
    'log_physio_density':'Log physiological density', 'log_health_expenditure':'Log health expenditure',
    'sanitation_access':'Sanitation access', 'urbanization_pct':'Urbanization',
    'fertility_rate':'Fertility rate', 'female_education':'Female education',
    'skilled_birth_attendants':'Skilled birth attendance', 'life_expectancy':'Life expectancy',
}

@st.cache_data
def load_ml_results():
    df = pd.read_csv(PROJECT_DIR / "notebooks/machine learning/INITIAL_model_performance_results.csv")
    required = {'Target','Feature_Set','Model','R2','RMSE','MAE'}
    if not required.issubset(df.columns):
        raise ValueError('Model performance CSV is missing required columns.')
    return df


def research_chart(fig, key):
    fig.update_layout(margin=dict(l=10,r=25,t=20,b=20), legend_title_text='')
    warm_chart(fig, width='stretch', key=key, config={'displaylogo':False})


def research_findings(data):
    page_intro("Research Findings", "Start with the summary or choose the statistical or machine learning tab to inspect the study's evidence. Change the health outcome or evaluation metric within a tab. The methods tab explains where the data come from and what the analyses can and cannot establish.", "Compare stillbirth regression performance using climate-only versus socioeconomic-only predictors.")
    st.info('These are fixed, full-study results for 2010–2020. Filters on other pages do not recalculate these models. No models are retrained here.')
    overview, statistics, ml, methods = st.tabs(['Summary · Main conclusions','Statistics · Adjusted associations','Machine learning · Prediction quality','Methods · Data and limitations'])
    with overview:
        st.write("This summary answers what the study found, in plain language. Statistical associations describe how indicators vary together after adjustment; prediction scores describe how accurately models estimate outcomes in held-out countries. These are different questions.")
        a,b,c = st.columns(3)
        a.metric('Adjusted vulnerability association', '+0.548 pp', help='Preterm birth rate per one standard deviation higher vulnerability; p = 0.008.')
        b.metric('Best stillbirth regression R²', '0.850', help='Socioeconomic-only linear regression; mean grouped cross-validation R².')
        c.metric('Best preterm regression R²', '0.003', help='Climate-only linear regression; mean grouped cross-validation R².')
        st.subheader('What the analyses show')
        st.markdown('**Climate vulnerability remains associated with preterm birth.** The association persists after adjusting for GDP, healthcare coverage and year, including across the five reported statistical specifications.')
        st.markdown('**Socioeconomic and health indicators are strong stillbirth predictors.** The best cross-validated regression uses socioeconomic indicators alone. Adding climate variables did not improve that linear model.')
        st.markdown('**Temperature anomalies alone are insufficient.** Annual temperature anomalies have a small negative adjusted association with preterm births and no clear adjusted association with stillbirths. This is not evidence that warming is protective.')
        st.markdown('**Preterm birth prediction is difficult.** Regression performance for unseen countries is near zero or negative in the main evaluations.')
        st.subheader('Implications for public health screening')
        st.write('Consider climate vulnerability, health-service capacity and socioeconomic context together when deciding where to investigate further. Use the Priority Countries page to identify relative screening flags, then validate them with local evidence. No result here establishes a causal effect or an individual clinical risk.')
    with statistics:
        st.write("Statistical regression estimates how an outcome varies with a predictor while accounting for other measured factors. Comparing the climate-only and adjusted models helps assess whether an association changes when economic output and healthcare coverage are included. Adjustment does not prove causality.")
        st.subheader('Climate associations before and after adjustment')
        indicator_guide(["temp_anomaly", "vulnerability", "gdp_per_capita", "uhc_index"], heading="Definitions of the regression predictors")
        outcome = st.radio('Health outcome', ['preterm_pct','stillbirth_per1000'], format_func=label, horizontal=True, key='research_stat_outcome')
        st.write(INDICATORS[outcome][3] + " " + INDICATORS[outcome][4])
        st.write("**Read the bars:** Each pair compares estimates for the same predictor before and after including GDP and UHC (essential healthcare service coverage). Positive bars indicate higher estimated outcome values; negative bars indicate lower values. A standard deviation is a measure of how spread out the predictor is, used here to compare differently scaled indicators.")
        unit = 'Percentage points' if outcome=='preterm_pct' else 'Stillbirths per 1,000 total births' 
        pairs = [(-.149,-.180),(.701,.548)] if outcome=='preterm_pct' else [(-.045,-.070),(6.440,1.045)]
        fig = go.Figure()
        for j,(name,color) in enumerate([('Climate-only','#D99C50'),('GDP and UHC adjusted','#168477')]):
            fig.add_bar(name=name,x=['Annual temperature anomaly','Climate vulnerability'],y=[p[j] for p in pairs],marker_color=color,text=[f'{p[j]:+.3f}' for p in pairs],textposition='auto')
        fig.update_layout(barmode='group',height=330,yaxis_title=unit)
        research_chart(fig,'research_adjustment')
        st.caption('Both models include year fixed effects and use the same complete-case sample. Each coefficient represents a one-standard-deviation increase in the predictor.')
        a,b=st.columns(2)
        a.metric('Vulnerability coefficient attenuation','21.8%' if outcome=='preterm_pct' else '83.8%')
        b.metric('Adjusted vulnerability p-value','0.008' if outcome=='preterm_pct' else '0.046')
        if outcome=='preterm_pct':
            st.write('The positive vulnerability association remains after adjustment and is statistically significant in all five reported specifications.')
        else:
            st.write('The vulnerability coefficient becomes much smaller after adjustment. The remaining association is borderline at the conventional 5% significance level.')
        st.caption("Attenuation means the estimated vulnerability coefficient became smaller after adjustment. A p-value measures how incompatible the data are with a zero coefficient under the model assumptions; it is not the probability that a finding is true. The conventional 0.05 threshold is not a measure of practical importance.")
        st.subheader('Adjusted coefficients and 95% confidence intervals')
        st.write("Each dot is an estimated association after adjustment; its horizontal line shows the 95% confidence interval (statistical uncertainty). The vertical zero line represents no estimated association. Longer intervals mean greater uncertainty. Log GDP means GDP on a logarithmic scale, used to reduce the influence of very large values.")
        coef = pd.DataFrame(RESEARCH_COEFFICIENTS, columns=['Outcome','Variable','Coefficient','CI lower','CI upper','p'])
        coef = coef.loc[coef.Outcome.eq(outcome)].copy()
        coef['Predictor'] = coef.Variable.map(RESEARCH_LABELS)
        coef['p-value'] = coef.p.map(lambda x: '<0.001' if x==0 else f'{x:.3f}')
        fig=go.Figure(go.Scatter(x=coef.Coefficient,y=coef.Predictor,mode='markers',marker=dict(size=10,color='#168477'),error_x=dict(type='data',symmetric=False,array=coef['CI upper']-coef.Coefficient,arrayminus=coef.Coefficient-coef['CI lower']),customdata=coef[['CI lower','CI upper','p-value']].to_numpy(),hovertemplate='%{y}<br>Estimate: %{x:.4f}<br>95% CI: [%{customdata[0]}, %{customdata[1]}]<br>p: %{customdata[2]}<extra></extra>'))
        fig.add_vline(x=0,line_dash='dash',line_color='gray')
        fig.update_layout(height=290,xaxis_title=f'{unit} per 1 SD increase',yaxis=dict(autorange='reversed'))
        research_chart(fig,'research_forest')
        st.caption('Intervals crossing zero are not statistically significant at the conventional 5% level. Associations are not causal estimates.')
        with st.expander('Regression results and sensitivity checks'):
            st.dataframe(coef[['Predictor','Coefficient','CI lower','CI upper','p-value']],hide_index=True,width='stretch')
            st.download_button('Download adjusted coefficients',coef[['Predictor','Coefficient','CI lower','CI upper','p-value']].to_csv(index=False),'adjusted_coefficients.csv','text/csv',key='research_coef_download')
            sens = [[-0.180,0.548,True,True],[-0.243,0.492,False,True],[-0.024,0.068,True,True],[-0.882,2.100,False,True],[-0.319,0.969,True,True]] if outcome=='preterm_pct' else [[-0.070,1.045,False,True],[-0.187,0.958,False,False],[-0.049,0.235,True,True],[-0.021,2.599,False,True]]
            names=['Adjusted','Country means','Log outcome','Birth-weighted','National-data preterm only'][:len(sens)]
            table=pd.DataFrame(sens,columns=['Temperature coef.','Vulnerability coef.','Temperature p < 0.05','Vulnerability p < 0.05'])
            table.insert(0,'Specification',names)
            st.dataframe(table,hide_index=True,width='stretch')
            st.caption('Log-outcome coefficients are on the log scale; their magnitudes are not directly comparable with level-outcome coefficients. Weighting uses live births, as in the original analysis.')
            st.caption('Sensitivity checks repeat the analysis under alternative assumptions to see whether conclusions persist. Variance inflation factors (VIF) indicate how much overlap between predictors inflates coefficient uncertainty.')
            st.write('Variance inflation factors: annual anomaly 1.09, vulnerability 3.67, log GDP 4.63 and UHC 4.50. The predictors overlap, so individual coefficients need careful interpretation.')
        st.caption('Source: Reproductive_Health_Analysis-4.ipynb, saved regression and sensitivity outputs. Rounded values follow the notebook.')
    with ml:
        st.write("Machine learning models estimate country-level health outcomes from climate, economic and health-system indicators. The study tests their accuracy on countries held out from training, not on future pregnancies or future years.")
        st.subheader('Predictive performance on held-out countries')
        st.write("Choose an outcome and evaluation metric. Each group of bars compares three algorithms trained with the same type of inputs: climate only, socioeconomic/health only, or both combined. Linear regression fits a linear relationship; a decision tree uses branching rules; a random forest combines many trees.")
        target=st.radio('Outcome',['stillbirth_per1000','preterm_pct'],format_func=label,horizontal=True,key='research_ml_outcome')
        metric=st.radio('Evaluation metric',['R2','RMSE','MAE'],format_func=lambda x:'R²' if x=='R2' else x,horizontal=True,key='research_ml_metric')
        st.write(INDICATORS[target][3] + " " + INDICATORS[target][4])
        st.markdown("**R² (predictive fit):** higher is better; 1 is perfect, 0 matches the mean baseline and negative values are worse than that baseline. **RMSE (root mean squared error):** typical error scale that penalizes large errors more heavily. **MAE (mean absolute error):** average absolute difference between predictions and observed values. Lower error is better for both.")
        try:
            results=load_ml_results()
        except (OSError,ValueError) as exc:
            st.error(f'Model performance results unavailable: {exc}')
        else:
            selected=results.loc[results.Target.eq(target)].copy()
            selected['Feature set']=selected.Feature_Set.map({'1. Climate Only':'Climate only','2. Socioeconomic Only':'Socioeconomic only','3. Combined (Climate + Socio)':'Combined'})
            best=selected.loc[selected[metric].idxmax() if metric=='R2' else selected[metric].idxmin()]
            st.metric('Best selected metric',f'{best[metric]:.3f}',help=f'{best.Model} · {best["Feature set"]}')
            st.caption(f'{best.Model} · {best["Feature set"]}')
            fig=px.bar(selected,x='Feature set',y=metric,color='Model',barmode='group',category_orders={'Feature set':['Climate only','Socioeconomic only','Combined']},color_discrete_sequence=['#168477','#D99C50','#7295BC'],hover_data=['R2','RMSE','MAE'])
            fig.update_layout(height=370,yaxis_title='R²' if metric=='R2' else metric)
            research_chart(fig,'research_ml_performance')
            st.caption('Higher R² is better; negative R² indicates worse performance than the fold-specific mean baseline. Lower RMSE and MAE are better; error units are percentage points for preterm birth and stillbirths per 1,000 total births for stillbirth.')
            with st.expander('All model evaluation results for this outcome'):
                st.dataframe(selected[['Feature set','Model','R2','RMSE','MAE']],hide_index=True,width='stretch')
                st.download_button('Download all 18 model evaluations',results.to_csv(index=False),'model_evaluations.csv','text/csv')
        st.subheader('Random forest feature importance')
        st.write("This horizontal bar chart shows how much each input helped the fitted forest split observations and reduce prediction error during training, expressed as a share of total importance. Longer bars indicate more model importance, not a larger causal effect. The scores do not tell us whether an indicator increases or decreases the outcome.")
        with st.expander("What do the 15 model inputs mean?"):
            for key in ["temp_anomaly", "temp_anomaly_5yr", "vulnerability", "readiness", "gdp_per_capita", "uhc_index"]:
                st.markdown(f"**{label(key)}:** {INDICATORS[key][3]} Unit: {INDICATORS[key][1]}.")
            st.markdown("""**Population density:** people per square kilometre of land.  
**Physiological density:** people per square kilometre of arable land.  
**Health expenditure:** health spending per person (US dollars).  
**Sanitation access:** share of people using at least basic sanitation services.  
**Urbanization:** share of people living in urban areas.  
**Fertility rate:** births per woman.  
**Female education:** female secondary school enrollment (gross percentage).  
**Skilled birth attendance:** percentage of births attended by skilled health personnel.  
**Life expectancy:** expected years of life at birth.""")
            st.caption("Socioeconomic definitions follow the World Bank indicators used in the project's cleaning notebook. Log-transformed predictors use a logarithmic scale to reduce skew; the underlying indicator retains its original meaning.")
        importance=pd.DataFrame(RESEARCH_IMPORTANCE,columns=['Outcome','Feature','Importance (%)'])
        importance=importance.loc[importance.Outcome.eq(target)].sort_values('Importance (%)')
        importance['Predictor']=importance.Feature.map(RESEARCH_LABELS)
        importance['Group']=np.where(importance.Feature.isin(['temp_anomaly','temp_anomaly_5yr','vulnerability','readiness']),'Climate','Socioeconomic / health')
        fig=px.bar(importance,x='Importance (%)',y='Predictor',color='Group',orientation='h',color_discrete_map={'Climate':'#D99C50','Socioeconomic / health':'#168477'},category_orders={'Predictor':importance.Predictor.tolist()})
        fig.update_layout(height=490)
        research_chart(fig,'research_importance')
        st.caption('Impurity-based importance from the combined random forest fitted to the full sample; not causal effects or independent contributions. Values are rounded from the saved notebook output.')
        if target=='preterm_pct':
            st.warning('The combined random forest has poor grouped validation R² for preterm birth. Treat its importance rankings cautiously.')
        else:
            st.write('UHC, life expectancy and skilled birth attendance account for about 85% of reported importance.')
        st.subheader('Higher-burden classification')
        st.write("Instead of predicting a numerical rate, this analysis classifies country-year observations as higher burden or not, using the study's upper-quartile threshold (75th percentile). It is separate from the annual median-based Priority Countries screening.")
        st.markdown("**Accuracy** is the share of all classifications that are correct. **F1 score** balances how many predicted higher-burden cases are correct (precision) with how many actual higher-burden cases are found (recall). F1 ranges from 0 to 1; accuracy is shown as a percentage. Higher values are better for both.")
        a,b,c=st.columns(3)
        preterm=target=='preterm_pct'
        a.metric('Upper-quartile threshold','9.29%' if preterm else '15.53 per 1,000')
        b.metric('Random forest CV accuracy','72.0%' if preterm else '93.5%')
        c.metric('Random forest CV F1','0.400' if preterm else '0.874')
        st.caption('Classification uses the study outcome’s 75th percentile and five-fold country-grouped out-of-fold predictions. Thresholds are descriptive, not clinical standards.')
        if preterm:
            st.write('The low F1 score indicates limited ability to identify higher-burden preterm observations. Accuracy alone can be misleading when the higher-burden class is relatively small.')
        with st.expander('Example rule from a separate shallow decision tree'):
            st.write('Sanitation access ≤ 72.99% and adaptation readiness ≤ 0.25 → higher-burden class.' if preterm else 'UHC index ≤ 55.50, skilled birth attendance ≤ 89.15%, and sanitation access ≤ 68.66% → higher-burden class.')
            st.caption('This is one simplified rule from a decision tree fitted on the full dataset. The accuracy and F1 above refer to the random forest classifier, not this tree. Do not use this rule for clinical or policy decisions.')
        st.caption('Sources: INITIAL_model_performance_results.csv, initial ML regressions.ipynb, continued ML regressions.ipynb.')
    with methods:
        st.write("Use this tab to understand how the study was conducted, how the models were evaluated, and which limitations matter when interpreting the results. The original sources and key methods are summarized here so no notebook access is needed.")
        st.subheader('Data coverage')
        cols=st.columns(3)
        cols[0].metric('Master country-year records',f'{len(data):,}')
        cols[1].metric('Countries / areas',data.iso3.nunique())
        cols[2].metric('Study years','2010–2020')
        st.write('The original statistical models use 1,977 complete-case observations from 181 countries / areas. The master dataset contains 2,200 country-year records.')
        st.markdown('**Statistical analysis.** Ordinary least squares with standardized predictors, year fixed effects and country-clustered standard errors. Climate-only and adjusted models use the same complete-case sample; sensitivity checks explore alternative specifications.')
        st.markdown('**Machine learning.** Linear regression, decision tree and random forest; five-fold GroupKFold by ISO3 holds entire countries out. Median imputation and linear-model scaling occur within the model pipelines. Reported regression scores average across folds. This is not a future-year forecasting evaluation.')
        st.markdown('**Priority screening.** Annual median thresholds for five-year warming and health burden, with additional low-readiness screening flags. This is descriptive and separate from the ML classifier.')
        st.subheader('Limitations and responsible use')
        st.markdown('- Country-level associations cannot establish individual risk or causal effects.\n- National temperature anomalies miss local extremes and individual exposure.\n- The vulnerability index overlaps with structural and health conditions.\n- 1,012 of 2,145 available preterm observations are model-based estimates without national input data in the master dataset.\n- Missing observations and excluded countries may affect representativeness.\n- Validation across countries is not proof of future performance or clinical usefulness.')
        st.subheader('Data sources')
        sources=pd.DataFrame([('Reproductive health','WHO / UNICEF; UN IGME'),('Temperature anomalies','FAOSTAT via KAPSARC'),('Climate vulnerability and readiness','ND-GAIN'),('Socioeconomic and health indicators','World Bank / WHO')],columns=['Domain','Source'])
        st.dataframe(sources,hide_index=True,width='stretch')
        st.caption('Analytical results reproduce saved notebook outputs and the supplied model-performance CSV. The dashboard does not rerun the analyses.')


def main():
    try:
        data = load_data()
    except (OSError, ValueError) as exc:
        st.error(f"Could not load master_dataset.csv: {exc}")
        st.stop()
    st.markdown(WARM_CSS, unsafe_allow_html=True)
    st.sidebar.title("Explore the dashboard")
    st.sidebar.caption("New here? Start with the study guide, or choose a section below.")
    page = st.sidebar.radio("Navigation", list(PAGES), format_func=lambda key: PAGES[key][0], key="page")
    # Full section descriptions remain in the landing page cards and page introductions.
    st.sidebar.divider()
    st.markdown('<div class="study-kicker">Global public health research · 2010–2020</div>', unsafe_allow_html=True)
    st.title("Climate & Reproductive Health Dashboard")
    st.caption("Country-level climate, pregnancy outcomes and socioeconomic conditions · 2010–2020")
    if page == "Start Here":
        start_here(data)
    elif page == "Global Explorer":
        global_explorer(data)
    elif page == "Country Explorer":
        country_explorer(data)
    elif page == "Relationship Explorer":
        relationship_explorer(data)
    elif page == "Country Comparison":
        country_comparison(data)
    elif page == "Priority Countries":
        priority_explorer(data)
    else:
        research_findings(data)
    st.divider()
    st.caption("Data Analytics and Machine Learning Project | Country-level associations do not establish causation.")


if __name__ == "__main__":
    main()
