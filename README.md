# India Weather Dashboard

Real-time weather tracking for Indian cities. Built with Streamlit, Plotly, and the Open-Meteo API (no API key needed).

## What It Does

- Current weather (temperature, feels like, humidity, wind speed, condition) for any Indian city or town
- 7-day forecast with interactive charts (temp highs/lows, rain probability, wind trends)
- Anomaly alerts for extreme heat, cold, heavy rain, and high winds
- Auto-refreshes every 30 minutes + manual refresh option
- Dark themed UI

## Tech Stack

Python · Streamlit · Plotly · Pandas · Open-Meteo API

## Run Locally

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Deploy on Streamlit Community Cloud

1. Push to GitHub
2. Go to [share.streamlit.io](https://share.streamlit.io/) → New app → select repo → set main file as `app.py` → Deploy
3. No API keys or secrets needed

## API

- Forecast: https://open-meteo.com/en/docs
- Geocoding: https://open-meteo.com/en/docs/geocoding-api

## Credits

Weather data by [Open-Meteo](https://open-meteo.com/) — [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)
