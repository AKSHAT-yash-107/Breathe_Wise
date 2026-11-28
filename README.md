# BreatheWise — Urban Air Quality Assistant

A location-aware GenAI assistant that turns live urban air-quality readings into practical daily routines, indoor air-quality actions, and lower-emission alternatives.

## Features
- City search with geocoding
- Live US AQI, European AQI, PM2.5, PM10, NO₂, O₃, CO and SO₂ readings
- Hourly AQI forecast visualization
- Personalized outdoor, indoor and sustainable-action recommendations
- Optional Groq-powered GenAI response generation
- Rule-based fallback so the core app works without an LLM key
- Responsive Streamlit interface

## Run locally

```bash
# Python 3.10+
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS/Linux
source .venv/bin/activate

pip install -r requirements.txt
streamlit run app.py
```

Open the local URL printed by Streamlit (usually http://localhost:8501).

## Enable GenAI

1. Copy `.env.example` to `.env`.
2. Add your Groq API key as `GROQ_API_KEY`.
3. Restart Streamlit.

Without a key, BreatheWise automatically uses a deterministic recommendation engine based on the live pollutant readings and AQI band. Never commit `.env` or expose your API key in a public repository.

## Data source
- Open-Meteo Geocoding API: https://geocoding-api.open-meteo.com/
- Open-Meteo Air Quality API: https://air-quality-api.open-meteo.com/

The app displays the provider's latest available current readings and forecast. AQI is a communication index, not a direct pollutant concentration. The recommendations are general information, not medical advice. Follow official local advisories.

## Suggested demo flow
1. Launch the app and search `Bhubaneswar`.
2. Show the AQI and pollutant cards.
3. Explain how PM2.5 changes the clean-air-room recommendations.
4. Change the lifestyle and household context, then refresh to show personalized advice.
5. Explain the impact of replacing short solo-car trips, reducing idling and avoiding indoor burning.

## Architecture

```text
User location + lifestyle
          |
          v
Open-Meteo Geocoding ----> Coordinates
                              |
                              v
                    Open-Meteo Air Quality
                              |
                              v
                     AQI + pollutant data
                              |
                 +------------+------------+
                 |                         |
                 v                         v
          Groq LLM (optional)       Rule-based fallback
                 |                         |
                 +------------+------------+
                              v
               Personalized clean-air plan
                              |
                              v
             Streamlit dashboard + AQI chart
```

## Evaluation notes
- **Code quality:** functions separated by responsibility; environment-based secrets; readable UI and data flow.
- **Security:** API key is read from environment and never requested in the UI or hardcoded.
- **Efficiency:** one geocoding request and one air-quality request per refresh; LLM call is optional.
- **Testing:** verify a valid city, invalid city, unavailable AQI, and no-LLM fallback.
- **Accessibility:** clear labels, text descriptions alongside AQI status, and recommendations not conveyed by color alone.
- **Problem alignment:** addresses outdoor routines, indoor air hacks, sustainable alternatives, location and lifestyle tailoring, and impact explanations.
