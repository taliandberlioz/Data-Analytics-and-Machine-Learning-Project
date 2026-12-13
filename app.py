"""Climate & Reproductive Health Dashboard — explorers and country comparison."""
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

@st.cache_data
def load_data():
    data = pd.read_csv(BASE_DIR / "master_dataset.csv")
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
        countrycolor="#A5ADB5", showland=True, landcolor="#F0F2F4",
        showocean=True, oceancolor="#E3EFF3", bgcolor="rgba(0,0,0,0)")
    fig.update_layout(height=510, margin=dict(l=0,r=0,t=10,b=65),
        paper_bgcolor="rgba(0,0,0,0)", clickmode="event+select", showlegend=False)
    return fig


def open_profile(iso, year):
    # Button callbacks run before Streamlit creates widgets for the next rerun.
    st.session_state["page"] = "Country Explorer"
    st.session_state["profile_country"] = iso
    st.session_state["profile_year"] = int(year)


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
    st.header("Global Explorer")
    st.write("Explore geographical patterns. Use the sidebar to narrow the map, or open Country Explorer to investigate one country.")
    a,b,c = st.columns(3)
    a.metric("Countries matching filters", filtered["iso3"].nunique())
    b.metric("With indicator data", available["iso3"].nunique())
    c.metric("Year", str(year))
    active = [region if region != "All regions" else "All regions"]
    if tuple(gdp) != (0,gdp_max): active.append(f"GDP {gdp[0]:,}–{gdp[1]:,} int. $")
    if tuple(uhc) != (0,100): active.append(f"UHC {uhc[0]}–{uhc[1]}")
    st.caption("Active map filters: " + " · ".join(active))
    st.subheader(f"{name} · {year}")
    st.caption(f"{definition} Unit: {unit}. Source: {source}.")
    with st.expander("How to interpret this indicator"):
        st.write(interpretation)
        st.caption("The color scale stays fixed across years and filters for this indicator.")
    if filtered.empty:
        st.warning("No countries match the filters. Expand the ranges or reset the filters.")
    elif available.empty:
        st.warning("No matching country has a value for this indicator.")
    fig = make_map(data, annual, filtered, key)
    event = st.plotly_chart(fig, width="stretch", on_select="rerun", selection_mode="points",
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
    with st.expander("View underlying map data"):
        table = filtered[["country_name","region_name","year",key]].sort_values("country_name")
        st.dataframe(table.rename(columns={"country_name":"Country", "region_name":"Region", "year":"Year", key:f"{name} ({unit})"}), hide_index=True, width="stretch")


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
        showframe=False, showcoastlines=True, coastlinecolor="#9AA6AD",
        showcountries=True, countrycolor="#A5ADB5",
        showland=True, landcolor="#F0F2F4",
        showocean=True, oceancolor="#E3EFF3",
        bgcolor="rgba(0,0,0,0)"
    )
    if not zoom:
        fig.update_geos(center=dict(lon=0, lat=10), projection_scale=1)
    fig.update_layout(height=420, margin=dict(l=0, r=0, t=0, b=0),
                      paper_bgcolor="rgba(0,0,0,0)", showlegend=False)
    return fig


def country_explorer(data):
    st.header("Country Explorer")
    st.write("Choose one country to view its health, climate and socioeconomic profile. Map filters do not apply here.")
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
    zoom = st.toggle("Zoom to selected country", value=True, key="profile_map_zoom")
    fig = make_country_map(iso, names[iso], zoom)
    st.plotly_chart(fig, width="stretch", key=f"profile_map_{iso}_{zoom}",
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
                    col.caption(unit)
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
    st.header("Relationship Explorer")
    st.write("Choose two indicators to investigate how they vary together across countries. Each point represents one country or area in the selected year.")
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
    x_key = a.selectbox("X-axis · explanatory indicator",list(INDICATORS),format_func=label,key="rel_x")
    y_key = b.selectbox("Y-axis · outcome or comparison indicator",list(INDICATORS),format_func=label,key="rel_y")
    with st.expander("Understand the selected indicators"):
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
    if pairs.empty:
        st.warning("No countries have both selected indicators under these filters. Try expanding the ranges or changing the indicators.")
        return
    a,b = st.columns(2)
    show_line = a.checkbox("Show overall linear trendline",key="rel_line")
    color_by_region = b.checkbox("Color countries by region",key="rel_color")
    st.plotly_chart(make_relationship_plot(pairs,x_key,y_key,fit,show_line,color_by_region),width="stretch",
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
    history = history_data(data, codes, key)
    if history[key].notna().any():
        st.plotly_chart(make_history_plot(history, codes, names, key, selected_year),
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
    st.header("Country Comparison")
    st.write("Compare two countries in the same year and explore their historical trajectories. Global Explorer and Relationship Explorer filters do not apply here.")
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
        col.plotly_chart(make_country_map(iso,names[iso],True), width="stretch",
                         key=f"comparison_map_{iso}",config={"scrollZoom":False,"displaylogo":False})
    st.caption("Teal indicates country location only. Some small territories may lack map geometry.")
    st.subheader("Side-by-side indicators")
    st.dataframe(comparison_table(data,codes,names,year),hide_index=True,width="stretch")
    rows = data.loc[data["year"].eq(year)].set_index("iso3").reindex(codes)
    st.caption("N/A indicates missing data. Each indicator uses its own measurement unit; values across different indicators are not directly comparable.")
    for iso in codes:
        if "preterm_modelled" in rows.columns and pd.notna(rows.loc[iso,"preterm_modelled"]) and rows.loc[iso,"preterm_modelled"] == 1:
            st.caption(f"{names[iso]}: the preterm estimate is modelled without national input data.")
    with st.expander("Understand the comparison indicators"):
        for key,(name,unit,source,definition,interpretation,_) in INDICATORS.items():
            st.markdown(f"**{name}** — {unit}")
            st.write(definition + " " + interpretation)
            st.caption(f"Source: {source}.")
    st.divider()
    render_history(data,codes,names,year,"compare_history")
    st.caption("Country-level differences reflect multiple factors and should not be interpreted as causal effects of climate change.")


def main():
    try:
        data = load_data()
    except (OSError, ValueError) as exc:
        st.error(f"Could not load master_dataset.csv: {exc}")
        st.stop()
    st.sidebar.title("Explore the dashboard")
    page = st.sidebar.radio("Navigation", ["Global Explorer", "Country Explorer", "Relationship Explorer", "Country Comparison"], key="page")
    st.sidebar.divider()
    st.title("Climate & Reproductive Health Dashboard")
    st.caption("Country-level climate, pregnancy outcomes and socioeconomic conditions · 2010–2020")
    if page == "Global Explorer":
        global_explorer(data)
    elif page == "Country Explorer":
        country_explorer(data)
    elif page == "Relationship Explorer":
        relationship_explorer(data)
    else:
        country_comparison(data)
    st.divider()
    st.caption("Data Analytics and Machine Learning Project | Country-level associations do not establish causation.")


if __name__ == "__main__":
    main()
