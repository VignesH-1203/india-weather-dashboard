# India Weather Dashboard — Live | Open-Meteo API | Streamlit + Plotly

import datetime
import streamlit as st
import requests
import pandas as pd
import plotly.graph_objects as go

# Page config & dark theme
st.set_page_config(
    page_title="India Weather Dashboard",
    page_icon="🌦️",
    layout="wide",
    initial_sidebar_state="expanded",
)

DARK_CSS = """
<style>
/* Global dark background */
html, body, [data-testid="stAppViewContainer"], [data-testid="stApp"],
[data-testid="stHeader"], [data-testid="stToolbar"] {
    background-color: #0e1117 !important;
    color: #fafafa !important;
}
[data-testid="stSidebar"] {
    background-color: #161b22 !important;
}
[data-testid="stSidebar"] * {
    color: #fafafa !important;
}

/* Metric cards */
[data-testid="stMetric"] {
    background-color: #1c2333 !important;
    border: 1px solid #30363d !important;
    border-radius: 8px !important;
    padding: 12px 16px !important;
}
[data-testid="stMetric"] label,
[data-testid="stMetric"] [data-testid="stMetricValue"],
[data-testid="stMetric"] [data-testid="stMetricDelta"] {
    color: #fafafa !important;
}

/* Alert banners */
.alert-banner {
    padding: 12px 18px;
    border-radius: 8px;
    margin-bottom: 8px;
    font-weight: 600;
    font-size: 0.95rem;
}
.alert-red    { background-color: #5c1a1a; color: #ff6b6b; border-left: 4px solid #ff4444; }
.alert-blue   { background-color: #1a2a5c; color: #6bb5ff; border-left: 4px solid #4488ff; }
.alert-orange { background-color: #5c3a1a; color: #ffb86b; border-left: 4px solid #ff8844; }
.alert-yellow { background-color: #5c5c1a; color: #ffe66b; border-left: 4px solid #ffdd44; }

/* Ensure all markdown text is light */
.stMarkdown, .stMarkdown p, .stMarkdown li, .stMarkdown h1,
.stMarkdown h2, .stMarkdown h3, .stMarkdown h4, .stMarkdown span {
    color: #fafafa !important;
}

/* Selectbox / text input labels */
.stSelectbox label, .stTextInput label, .stMultiSelect label {
    color: #fafafa !important;
}

/* Tab labels */
button[data-baseweb="tab"] {
    color: #c9d1d9 !important;
}

/* Expander */
details summary span {
    color: #fafafa !important;
}

/* Attribution footer */
.attribution {
    text-align: center;
    color: #8b949e;
    font-size: 0.8rem;
    margin-top: 40px;
    padding: 16px 0;
    border-top: 1px solid #30363d;
}
.attribution a { color: #58a6ff; }
</style>
"""
st.markdown(DARK_CSS, unsafe_allow_html=True)

# Constants
POPULAR_CITIES = {
    "Mumbai": (19.0760, 72.8777),
    "Delhi": (28.6139, 77.2090),
    "Bangalore": (12.9716, 77.5946),
    "Hyderabad": (17.3850, 78.4867),
    "Chennai": (13.0827, 80.2707),
    "Kolkata": (22.5726, 88.3639),
    "Pune": (18.5204, 73.8567),
    "Ahmedabad": (23.0225, 72.5714),
    "Jaipur": (26.9124, 75.7873),
    "Lucknow": (26.8467, 80.9462),
    "Kochi": (9.9312, 76.2673),
    "Chandigarh": (30.7333, 76.7794),
    "Bhopal": (23.2599, 77.4126),
    "Visakhapatnam": (17.6868, 83.2185),
    "Coimbatore": (11.0168, 76.9558),
    "Nagpur": (21.1458, 79.0882),
    "Indore": (22.7196, 75.8577),
    "Shimla": (31.1048, 77.1734),
    "Guwahati": (26.1445, 91.7362),
    "Srinagar": (34.0837, 74.7973),
}

WMO_CODES = {
    0: ("Clear sky", "☀️"),
    1: ("Mainly clear", "🌤️"),
    2: ("Partly cloudy", "⛅"),
    3: ("Overcast", "☁️"),
    45: ("Fog", "🌫️"),
    48: ("Depositing rime fog", "🌫️"),
    51: ("Light drizzle", "🌦️"),
    53: ("Moderate drizzle", "🌦️"),
    55: ("Dense drizzle", "🌧️"),
    56: ("Light freezing drizzle", "🌧️"),
    57: ("Dense freezing drizzle", "🌧️"),
    61: ("Slight rain", "🌦️"),
    63: ("Moderate rain", "🌧️"),
    65: ("Heavy rain", "🌧️"),
    66: ("Light freezing rain", "🧊"),
    67: ("Heavy freezing rain", "🧊"),
    71: ("Slight snowfall", "🌨️"),
    73: ("Moderate snowfall", "🌨️"),
    75: ("Heavy snowfall", "❄️"),
    77: ("Snow grains", "❄️"),
    80: ("Slight rain showers", "🌦️"),
    81: ("Moderate rain showers", "🌧️"),
    82: ("Violent rain showers", "⛈️"),
    85: ("Slight snow showers", "🌨️"),
    86: ("Heavy snow showers", "❄️"),
    95: ("Thunderstorm", "⛈️"),
    96: ("Thunderstorm with slight hail", "⛈️"),
    99: ("Thunderstorm with heavy hail", "⛈️"),
}

AUTO_REFRESH_SECONDS = 1800

# API helpers

@st.cache_data(ttl=900)
def geocode_city(city_name: str):
    url = "https://geocoding-api.open-meteo.com/v1/search"
    params = {"name": city_name, "count": 5, "language": "en", "format": "json"}
    try:
        resp = requests.get(url, params=params, timeout=10)
        resp.raise_for_status()
        data = resp.json()
        if "results" not in data or len(data["results"]) == 0:
            return None
        for r in data["results"]:
            if r.get("country_code") == "IN":
                return (r["name"], r["latitude"], r["longitude"])
        r = data["results"][0]
        return (r["name"], r["latitude"], r["longitude"])
    except Exception:
        return None


@st.cache_data(ttl=900)
def fetch_weather(lat: float, lon: float):
    url = "https://api.open-meteo.com/v1/forecast"
    params = {
        "latitude": lat,
        "longitude": lon,
        "current": "temperature_2m,relative_humidity_2m,apparent_temperature,weather_code,wind_speed_10m",
        "daily": "temperature_2m_max,temperature_2m_min,precipitation_probability_max,wind_speed_10m_max,weather_code",
        "timezone": "Asia/Kolkata",
        "forecast_days": 7,
    }
    try:
        resp = requests.get(url, params=params, timeout=10)
        resp.raise_for_status()
        return resp.json()
    except requests.RequestException as e:
        st.error(f"Failed to fetch weather data. Please try again later.\n\nError: {e}")
        return None


def decode_wmo(code: int):
    return WMO_CODES.get(code, ("Unknown", "❓"))


# Sidebar
st.sidebar.title("🌦️ Dashboard Controls")

selected_city = st.sidebar.selectbox(
    "Quick-select a city",
    options=["— Choose —"] + list(POPULAR_CITIES.keys()),
    index=0,
)

st.sidebar.markdown("**— OR —**")

manual_city = st.sidebar.text_input(
    "Type any Indian city / town",
    placeholder="e.g. Varanasi, Mysuru, Darjeeling…",
)

st.sidebar.markdown("---")

if st.sidebar.button("🔄 Refresh Now"):
    st.cache_data.clear()
    st.rerun()

st.sidebar.markdown("---")
st.sidebar.caption("Data refreshes automatically every 30 minutes.")
st.sidebar.caption(
    "Weather data by [Open-Meteo](https://open-meteo.com/) — "
    "[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)"
)

# Resolve the primary city
city_name = None
lat, lon = None, None

if manual_city.strip():
    result = geocode_city(manual_city.strip())
    if result:
        city_name, lat, lon = result
    else:
        st.error(
            f"Could not find **{manual_city}** in the Open-Meteo database. "
            "Please check the spelling or try a nearby larger city."
        )
elif selected_city != "— Choose —":
    city_name = selected_city
    lat, lon = POPULAR_CITIES[selected_city]

# Dashboard title
st.title("🌦️ India Weather Dashboard — Live")
now_str = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=5, minutes=30))).strftime(
    "%d %b %Y, %I:%M %p IST"
)
st.caption(f"Last Updated: {now_str}")

# Main content
if city_name and lat is not None:
    weather = fetch_weather(lat, lon)

    if weather:
        cur = weather.get("current", {})
        daily = weather.get("daily", {})

        temp = cur.get("temperature_2m")
        feels = cur.get("apparent_temperature")
        humidity = cur.get("relative_humidity_2m")
        wind = cur.get("wind_speed_10m")
        wmo_code = cur.get("weather_code", 0)
        desc, emoji = decode_wmo(wmo_code)

        # Anomaly alerts
        alerts = []
        if temp is not None and temp > 40:
            alerts.append(("red", f"🔥 Extreme Heat Alert — {city_name} is at {temp}°C!"))
        if temp is not None and temp < 5:
            alerts.append(("blue", f"🥶 Extreme Cold Alert — {city_name} is at {temp}°C!"))
        if wind is not None and wind > 50:
            alerts.append(("yellow", f"💨 High Wind Alert — Wind speed is {wind} km/h in {city_name}!"))

        daily_precip = daily.get("precipitation_probability_max", [])
        daily_max_temp = daily.get("temperature_2m_max", [])
        daily_min_temp = daily.get("temperature_2m_min", [])
        daily_wind = daily.get("wind_speed_10m_max", [])
        daily_dates = daily.get("time", [])

        for i, p in enumerate(daily_precip):
            if p is not None and p > 70:
                d = daily_dates[i] if i < len(daily_dates) else "upcoming"
                alerts.append(("orange", f"🌧️ Heavy Rain Likely ({p}% chance) on {d} in {city_name}"))
                break

        for i, t in enumerate(daily_max_temp):
            if t is not None and t > 40:
                d = daily_dates[i] if i < len(daily_dates) else "upcoming"
                alerts.append(("red", f"🔥 Extreme Heat Expected — {t}°C on {d} in {city_name}"))
                break

        for i, t in enumerate(daily_min_temp):
            if t is not None and t < 5:
                d = daily_dates[i] if i < len(daily_dates) else "upcoming"
                alerts.append(("blue", f"🥶 Extreme Cold Expected — {t}°C on {d} in {city_name}"))
                break

        for i, w in enumerate(daily_wind):
            if w is not None and w > 50:
                d = daily_dates[i] if i < len(daily_dates) else "upcoming"
                alerts.append(("yellow", f"💨 High Wind Expected — {w} km/h on {d} in {city_name}"))
                break

        if alerts:
            for color, msg in alerts:
                st.markdown(
                    f'<div class="alert-banner alert-{color}">{msg}</div>',
                    unsafe_allow_html=True,
                )
        else:
            st.markdown(
                '<div class="alert-banner" style="background-color:#1a3a1a; color:#6bff6b; '
                'border-left:4px solid #44ff44;">✅ No weather alerts for '
                f"{city_name} — conditions look normal.</div>",
                unsafe_allow_html=True,
            )

        # Current weather
        st.markdown(f"## {emoji} Current Weather in {city_name}")

        c1, c2, c3, c4, c5 = st.columns(5)
        c1.metric("🌡️ Temperature", f"{temp}°C" if temp is not None else "N/A")
        c2.metric("🤒 Feels Like", f"{feels}°C" if feels is not None else "N/A")
        c3.metric("💧 Humidity", f"{humidity}%" if humidity is not None else "N/A")
        c4.metric("💨 Wind Speed", f"{wind} km/h" if wind is not None else "N/A")
        c5.metric("🌤️ Condition", desc)

        # 7-day forecast charts
        st.markdown("## 📅 7-Day Forecast")

        if daily_dates:
            dates = pd.to_datetime(daily_dates)
            date_labels = [d.strftime("%a %d %b") for d in dates]

            fig_temp = go.Figure()
            fig_temp.add_trace(go.Scatter(
                x=date_labels,
                y=daily_max_temp,
                mode="lines+markers",
                name="High °C",
                line=dict(color="#ff6b6b", width=3),
                marker=dict(size=8),
            ))
            fig_temp.add_trace(go.Scatter(
                x=date_labels,
                y=daily_min_temp,
                mode="lines+markers",
                name="Low °C",
                line=dict(color="#6bb5ff", width=3),
                marker=dict(size=8),
            ))
            fig_temp.update_layout(
                title="Daily Temperature — Highs & Lows",
                yaxis_title="Temperature (°C)",
                template="plotly_dark",
                paper_bgcolor="#0e1117",
                plot_bgcolor="#0e1117",
                height=400,
                legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="center", x=0.5),
            )

            fig_precip = go.Figure()
            fig_precip.add_trace(go.Bar(
                x=date_labels,
                y=daily_precip,
                marker_color="#ffb86b",
                name="Precipitation %",
            ))
            fig_precip.update_layout(
                title="Daily Precipitation Probability",
                yaxis_title="Probability (%)",
                yaxis=dict(range=[0, 100]),
                template="plotly_dark",
                paper_bgcolor="#0e1117",
                plot_bgcolor="#0e1117",
                height=380,
            )

            fig_wind = go.Figure()
            fig_wind.add_trace(go.Scatter(
                x=date_labels,
                y=daily_wind,
                mode="lines+markers",
                name="Max Wind km/h",
                line=dict(color="#a0e57c", width=3),
                marker=dict(size=8),
                fill="tozeroy",
                fillcolor="rgba(160,229,124,0.15)",
            ))
            fig_wind.update_layout(
                title="Daily Max Wind Speed",
                yaxis_title="Wind Speed (km/h)",
                template="plotly_dark",
                paper_bgcolor="#0e1117",
                plot_bgcolor="#0e1117",
                height=380,
            )

            st.plotly_chart(fig_temp, width="stretch")
            col_a, col_b = st.columns(2)
            with col_a:
                st.plotly_chart(fig_precip, width="stretch")
            with col_b:
                st.plotly_chart(fig_wind, width="stretch")

            with st.expander("📋 Daily Forecast Details"):
                daily_codes = daily.get("weather_code", [])
                rows = []
                for i, d in enumerate(date_labels):
                    code = daily_codes[i] if i < len(daily_codes) else 0
                    wdesc, wemoji = decode_wmo(code)
                    rows.append({
                        "Date": d,
                        "Condition": f"{wemoji} {wdesc}",
                        "High (°C)": daily_max_temp[i] if i < len(daily_max_temp) else "—",
                        "Low (°C)": daily_min_temp[i] if i < len(daily_min_temp) else "—",
                        "Rain %": daily_precip[i] if i < len(daily_precip) else "—",
                        "Wind (km/h)": daily_wind[i] if i < len(daily_wind) else "—",
                    })
                st.dataframe(pd.DataFrame(rows), width="stretch", hide_index=True)

else:
    st.info("👈 Select a city from the sidebar or type a city name to view its weather.")

# Footer
st.markdown(
    '<div class="attribution">'
    'Weather data provided by <a href="https://open-meteo.com/" target="_blank">Open-Meteo</a> '
    '— Licensed under <a href="https://creativecommons.org/licenses/by/4.0/" target="_blank">'
    "CC BY 4.0</a>. "
    "Built with Streamlit, Plotly & Pandas."
    "</div>",
    unsafe_allow_html=True,
)

# Auto-refresh

@st.fragment(run_every=AUTO_REFRESH_SECONDS)
def _auto_refresh():
    st.cache_data.clear()

_auto_refresh()
