import json
import os
from typing import Any

import requests
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware

load_dotenv()

app = FastAPI(title="BreatheWise API", version="2.0.0", description="Urban air quality and clean-air recommendations")
app.add_middleware(
    CORSMiddleware,
    allow_origins=os.getenv("CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173").split(","),
    allow_credentials=True,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["*"],
)

BASE = "https://air-quality-api.open-meteo.com/v1/air-quality"
GEO = "https://geocoding-api.open-meteo.com/v1/search"


def geocode(place: str) -> dict[str, Any]:
    response = requests.get(GEO, params={"name": place, "count": 1, "language": "en", "format": "json"}, timeout=15)
    response.raise_for_status()
    results = response.json().get("results", [])
    if not results:
        raise ValueError(f"Couldn't find '{place}'. Try a nearby city or a more specific spelling.")
    return results[0]


def fetch_air_quality(lat: float, lon: float) -> dict[str, Any]:
    params = {
        "latitude": lat,
        "longitude": lon,
        "current": "us_aqi,european_aqi,pm2_5,pm10,nitrogen_dioxide,ozone,carbon_monoxide,sulphur_dioxide",
        "hourly": "us_aqi,pm2_5,pm10",
        "forecast_days": 1,
        "timezone": "auto",
    }
    response = requests.get(BASE, params=params, timeout=20)
    response.raise_for_status()
    data = response.json()
    if "current" not in data:
        raise ValueError("The air-quality provider did not return current readings for this location.")
    return data


def aqi_profile(aqi: float) -> dict[str, str]:
    if aqi <= 50:
        return {"label": "Good", "tone": "good", "description": "Air quality is satisfactory. Most people can enjoy outdoor activities.", "emoji": "🌿"}
    if aqi <= 100:
        return {"label": "Moderate", "tone": "moderate", "description": "Air quality is acceptable. Unusually sensitive people may notice mild effects.", "emoji": "🌤️"}
    if aqi <= 150:
        return {"label": "Unhealthy for sensitive groups", "tone": "sensitive", "description": "Sensitive groups should reduce prolonged or heavy outdoor exertion.", "emoji": "😷"}
    if aqi <= 200:
        return {"label": "Unhealthy", "tone": "unhealthy", "description": "Everyone may begin to experience health effects. Reduce outdoor exertion.", "emoji": "⚠️"}
    if aqi <= 300:
        return {"label": "Very unhealthy", "tone": "very-unhealthy", "description": "Health alert: avoid prolonged outdoor activity and reduce exposure.", "emoji": "🚨"}
    return {"label": "Hazardous", "tone": "hazardous", "description": "Emergency conditions: stay indoors where possible and follow local advisories.", "emoji": "🆘"}


def build_fallback_advice(place: str, current: dict[str, Any], aqi: float, lifestyle: str = "Student / campus", household: str = "Shared accommodation / hostel") -> dict[str, Any]:
    pm25 = current.get("pm2_5") or 0
    pm10 = current.get("pm10") or 0
    level = aqi_profile(aqi)["label"]
    if aqi <= 50:
        outdoor = [
            "Walk, cycle or use public transport for short trips.",
            "Choose a park or low-traffic route for outdoor exercise.",
            "Keep up the habits that protect clean air: avoid unnecessary idling and open burning.",
        ]
        indoor = [
            "Ventilate when outdoor air is clean; close windows during nearby smoke or dust events.",
            "Wet-mop or damp-dust surfaces to avoid stirring settled dust.",
            "Avoid incense, smoking and unnecessary aerosol sprays indoors.",
        ]
    elif aqi <= 100:
        outdoor = [
            "Prefer walking or cycling on quieter streets, away from congested roads.",
            "If you are unusually sensitive, shorten intense outdoor workouts.",
            "Combine errands into one trip or use shared/public transport.",
        ]
        indoor = [
            "Ventilate during cleaner periods rather than during traffic peaks.",
            "Use a kitchen exhaust fan while cooking and avoid burning solid fuels.",
            "Damp-dust floors and keep indoor sources of smoke to a minimum.",
        ]
    else:
        outdoor = [
            "Move strenuous workouts indoors and shorten time beside busy roads.",
            "For essential outdoor trips, consider a well-fitting N95/FFP2 respirator.",
            "Delay non-essential trips; choose public transport or carpool rather than several separate vehicle trips.",
        ]
        indoor = [
            "Keep windows and doors closed while outdoor pollution is high; ventilate when readings improve.",
            "Run a correctly sized HEPA air purifier in the room you use most, if available.",
            "Avoid candles, incense, smoking, frying and vacuuming that can add or stir particles.",
        ]
    if pm25 >= 25:
        indoor.insert(0, "Fine particles (PM2.5) are elevated: prioritize a clean-air room and particle filtration if available.")
    if pm10 >= 50:
        outdoor.append("Dust is a concern: avoid dusty construction corridors and choose cleaner, less exposed routes.")
    # Tailor deterministic fallback guidance even when Gemini is unavailable.
    routine = lifestyle.lower()
    home = household.lower()

    if "student" in routine or "campus" in routine:
        outdoor[0] = "Plan walks between classes on lower-traffic campus paths; shorten outdoor sports when AQI is elevated."
        outdoor[1] = "Move strenuous practice or long study breaks indoors when air quality worsens."
    elif "office" in routine or "commut" in routine:
        outdoor[0] = "Choose a route set back from congested roads and avoid waiting beside idling traffic."
        outdoor[1] = "If possible, shift outdoor breaks away from peak traffic periods."
    elif "work from home" in routine:
        outdoor[0] = "Group essential errands and choose a lower-traffic route when you go out."
        indoor[0] = "Ventilate your work area during cleaner periods; close windows when outdoor pollution rises."
    elif "outdoor" in routine:
        outdoor[0] = "Reduce time close to traffic, dust and visible smoke during your work shift."
        outdoor[1] = "Take breaks in the cleanest available indoor or sheltered area when practical."

    if "hostel" in home or "shared" in home:
        indoor[1] = "Keep your sleeping/study area dust-free with damp wiping; coordinate shared-space ventilation with roommates."
        indoor[2] = "Avoid adding indoor smoke from incense, cigarettes or aerosols; choose low-cost steps you can control."
    elif "apartment" in home or "flat" in home:
        indoor[1] = "Use kitchen exhaust while cooking and keep the cooking area ventilated when outdoor air permits."
    elif "independent" in home or "house" in home:
        indoor[1] = "Reduce indoor dust with damp cleaning and ventilate rooms during cleaner outdoor periods."

    sustainable = [
        "Replace a short solo-car trip with walking, cycling or a shared ride when air quality and personal safety allow.",
        "Avoid vehicle idling to reduce exhaust emissions where people live, study and work.",
        "Avoiding indoor burning and using cleaner cooking practices reduces household smoke and emissions.",
    ]
    return {
        "summary": f"For {place}, the current US AQI is {round(aqi)} ({level}). Your plan should respond to today's measured conditions, not a fixed routine.",
        "outdoor": outdoor,
        "indoor": indoor,
        "sustainable": sustainable,
        "caution": "This is general guidance, not a medical diagnosis. Follow local government alerts and your clinician's advice.",
    }


def generate_ai_advice(
    place: str,
    current: dict[str, Any],
    aqi: float,
    lifestyle: str,
    household: str,
) -> dict[str, Any] | None:
    """Generate personalized, schema-checked advice with the Gemini API."""
    api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
    if not api_key:
        return None

    try:
        from google import genai
        from google.genai import types

        client = genai.Client(api_key=api_key)
        model = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")

        prompt = f"""
You are BreatheWise, an evidence-conscious urban air-quality assistant.

Create practical, personalized advice using only the measured data and user context below.
Do not invent measurements, forecasts, medical diagnoses, or exact percentage reductions.

LOCATION: {place}
CURRENT US AQI: {aqi}
POLLUTANTS (µg/m³ unless otherwise stated):
- PM2.5: {current.get("pm2_5")}
- PM10: {current.get("pm10")}
- NO2: {current.get("nitrogen_dioxide")}
- O3: {current.get("ozone")}
- CO: {current.get("carbon_monoxide")}
- SO2: {current.get("sulphur_dioxide")}

USER CONTEXT:
- Daily routine: {lifestyle}
- Living arrangement: {household}

Personalization requirements:
- For students/campus users, consider class schedules, walking between buildings,
  outdoor sports, and shared study spaces.
- For office commuters, consider commute timing, traffic corridors, and work breaks.
- For work-from-home users, consider indoor ventilation and room-level exposure.
- For outdoor workers, prioritize practical exposure reduction during work shifts.
- For hostel/shared accommodation users, suggest realistic actions that do not require
  owning appliances or controlling the whole building.
- For apartment/house users, tailor indoor ventilation and cooking suggestions to that setting.
- Keep advice proportional to the measured AQI and pollutant readings.

Return exactly one JSON object with:
- summary: string, two concise sentences
- outdoor: array of exactly 3 actionable strings
- indoor: array of exactly 3 actionable strings
- sustainable: array of exactly 3 realistic actions with a plausible air-quality/emissions benefit
- caution: one concise general-information disclaimer

Mention vulnerable groups when relevant. Avoid alarmist language.
"""

        response = client.models.generate_content(
            model=model,
            contents=prompt,
            config=types.GenerateContentConfig(
                temperature=0.35,
                response_mime_type="application/json",
            ),
        )

        if not response.text:
            return None

        advice = json.loads(response.text)
        required = {"summary", "outdoor", "indoor", "sustainable", "caution"}

        if not isinstance(advice, dict) or not required.issubset(advice):
            return None

        if not isinstance(advice["summary"], str) or not isinstance(advice["caution"], str):
            return None

        for key in ("outdoor", "indoor", "sustainable"):
            if (
                not isinstance(advice[key], list)
                or len(advice[key]) != 3
                or not all(isinstance(item, str) and item.strip() for item in advice[key])
            ):
                return None

        return advice

    except Exception as exc:
        # Keep the API available even when Gemini is rate-limited or unreachable.
        print(f"Gemini advice generation failed: {type(exc).__name__}: {exc}")
        return None


def summarize_aqi_trend(hourly: dict[str, Any]) -> dict[str, Any]:
    """Summarize the next available hourly AQI values; not a historical trend."""
    values = [v for v in hourly.get("us_aqi", []) if isinstance(v, (int, float))]
    if len(values) < 2:
        return {"direction": "unavailable", "change": None, "message": "Not enough hourly AQI data to estimate a trend."}

    # Compare the first and last available forecast values.
    change = round(float(values[-1]) - float(values[0]), 1)
    if change >= 5:
        direction, message = "worsening", "Forecast AQI is trending upward over the available hours."
    elif change <= -5:
        direction, message = "improving", "Forecast AQI is trending downward over the available hours."
    else:
        direction, message = "stable", "Forecast AQI is relatively stable over the available hours."
    return {
        "direction": direction,
        "change": change,
        "start_aqi": round(float(values[0]), 1),
        "end_aqi": round(float(values[-1]), 1),
        "message": message,
        "basis": "first versus last available hourly forecast value",
    }


@app.get("/api/health")
def health():
    return {"status": "ok", "service": "BreatheWise API", "version": "2.0.0"}


@app.get("/api/analyze")
def analyze(
    city: str = Query(default="Bhubaneswar", min_length=2, max_length=100),
    lifestyle: str = Query(default="Student / campus", max_length=80),
    household: str = Query(default="Shared accommodation / hostel", max_length=80),
):
    try:
        location = geocode(city.strip())
        data = fetch_air_quality(location["latitude"], location["longitude"])
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except requests.RequestException as exc:
        raise HTTPException(status_code=502, detail="The live air-quality provider is temporarily unavailable. Please retry.") from exc

    current = data["current"]
    aqi = current.get("us_aqi")
    if aqi is None:
        raise HTTPException(status_code=503, detail="US AQI is unavailable for this location right now. Please try again later.")

    place = f"{location.get('name', city)}, {location.get('country', '')}".strip(", ")
    advice = generate_ai_advice(place, current, float(aqi), lifestyle, household)
    ai_used = advice is not None
    if advice is None:
        advice = build_fallback_advice(place, current, float(aqi), lifestyle, household)

    return {
        "location": {
            "name": location.get("name", city),
            "admin1": location.get("admin1"),
            "country": location.get("country"),
            "latitude": location["latitude"],
            "longitude": location["longitude"],
            "timezone": data.get("timezone"),
        },
        "current": current,
        "current_units": data.get("current_units", {}),
        "hourly": data.get("hourly", {}),
        "profile": aqi_profile(float(aqi)),
        "trend": summarize_aqi_trend(data.get("hourly", {})),
        "advice": advice,
        "ai_used": ai_used,
        "source": "Open-Meteo Air Quality API",
    }


@app.get("/api/compare")
def compare_cities(
    cities: str = Query(..., min_length=3, description="Comma-separated city names; maximum 5"),
):
    """Compare current AQI for up to five cities."""
    names = [name.strip() for name in cities.split(",") if name.strip()]
    if len(names) < 2 or len(names) > 5:
        raise HTTPException(status_code=400, detail="Provide between 2 and 5 comma-separated cities.")

    results = []
    for name in names:
        try:
            location = geocode(name)
            data = fetch_air_quality(location["latitude"], location["longitude"])
            aqi = data.get("current", {}).get("us_aqi")
            if aqi is None:
                results.append({"city": name, "available": False, "error": "AQI unavailable"})
                continue
            results.append({
                "city": location.get("name", name),
                "admin1": location.get("admin1"),
                "country": location.get("country"),
                "aqi": round(float(aqi), 1),
                "profile": aqi_profile(float(aqi)),
                "available": True,
            })
        except (ValueError, requests.RequestException) as exc:
            results.append({"city": name, "available": False, "error": str(exc)})

    ranked = sorted(
        [item for item in results if item["available"]],
        key=lambda item: item["aqi"],
    )
    return {
        "results": results,
        "ranking": [item["city"] for item in ranked],
        "best_air_quality": ranked[0]["city"] if ranked else None,
        "worst_air_quality": ranked[-1]["city"] if ranked else None,
        "source": "Open-Meteo Air Quality API",
    }
