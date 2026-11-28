import os
import json
from datetime import datetime
from typing import Dict, Any

import requests
import streamlit as st
from dotenv import load_dotenv

load_dotenv()

st.set_page_config(page_title="BreatheWise | Urban Air Assistant", page_icon="🌿", layout="wide")

# ---------- Design ----------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Mono:wght@400;500&family=DM+Sans:wght@400;500;600;700;800&family=Space+Grotesk:wght@500;600;700&display=swap');
:root { --ink:#17211d; --muted:#748079; --line:#e7ebe7; --paper:#f6f8f5; --lime:#c9f36a; --green:#254d3d; }
html, body, [class*="css"] { font-family:'DM Sans',sans-serif; }
.stApp { background:var(--paper); color:var(--ink); }
.block-container { max-width:1440px; padding:1.5rem 2.3rem 2rem; }
#MainMenu, footer, header {visibility:hidden;}
[data-testid="stSidebar"] { background:#17231e; border-right:1px solid #26352e; }
[data-testid="stSidebar"] * { color:#eef4ed !important; }
[data-testid="stSidebar"] [data-baseweb="input"], [data-testid="stSidebar"] [data-baseweb="select"] { background:#26352e; border-color:#405047; }
[data-testid="stSidebar"] [data-testid="stWidgetLabel"] p { color:#aab8ad !important; font-size:.78rem; font-weight:600; }
[data-testid="stSidebar"] .stButton>button { background:var(--lime); color:#17231e !important; border:0; border-radius:10px; font-weight:800; }
[data-testid="stSidebar"] .stButton>button:hover { background:#d9ff86; }
.brandline { display:flex; justify-content:space-between; align-items:center; padding:0 0 1.15rem; border-bottom:1px solid var(--line); margin-bottom:1.8rem; }
.brand { font-family:'Space Grotesk'; font-weight:700; font-size:1.05rem; letter-spacing:-.4px; display:flex; align-items:center; gap:10px; }
.brandmark { width:30px;height:30px;border-radius:9px;background:var(--lime);color:#17231e;display:grid;place-items:center;font-size:17px; }
.topmeta { color:var(--muted);font-size:.78rem; }
.eyebrow { font:600 .68rem 'DM Mono'; letter-spacing:1.4px; color:#718078; text-transform:uppercase; }
.page-title { font:700 clamp(1.8rem,3vw,2.7rem) 'Space Grotesk'; letter-spacing:-1.5px; line-height:1.08; margin:.45rem 0 .55rem; color:#17211d; }
.page-sub { color:#6d7971; font-size:.94rem; margin-bottom:1.5rem; }
.hero-card { background:#17231e; border-radius:22px; padding:26px 28px; color:#f4f8f2; position:relative; overflow:hidden; min-height:245px; }
.hero-card:after { content:''; position:absolute; width:290px;height:290px;border:1px solid #52664f;border-radius:50%;right:-45px;top:-100px;box-shadow:0 0 0 28px #ffffff05,0 0 0 58px #ffffff04; }
.hero-kicker { color:#a6bb9c;font:500 .68rem 'DM Mono';letter-spacing:1.5px;text-transform:uppercase; }
.hero-number { font:700 clamp(4rem,7vw,6.2rem) 'Space Grotesk'; letter-spacing:-5px; line-height:1.05; margin:.45rem 0 .2rem; color:#d2f879; }
.hero-label { font-size:1rem;font-weight:700;color:#f3f6ef; }
.hero-desc { color:#b7c2b8;font-size:.86rem;max-width:470px;margin-top:.7rem;line-height:1.55; }
.hero-side { position:relative;z-index:1;text-align:right;padding-top:12px; }
.status-pill { display:inline-block;border-radius:99px;padding:7px 12px;background:#2b3c32;color:#d2f879;font:500 .72rem 'DM Mono';letter-spacing:.3px; }
.hero-location { color:#dfe8dd;font-size:1.05rem;font-weight:700;margin-top:1.1rem; }
.hero-time { color:#8fa095;font: .7rem 'DM Mono';margin-top:5px; }
.stat-card { background:#fff;border:1px solid var(--line);border-radius:16px;padding:17px 18px;min-height:112px; }
.stat-label { color:#7b877f;font:500 .67rem 'DM Mono';letter-spacing:.8px;text-transform:uppercase; }
.stat-value { color:#17231e;font:700 1.8rem 'Space Grotesk';margin-top:8px;letter-spacing:-.8px; }
.stat-unit { color:#7b877f;font-size:.78rem;font-weight:500; }
.stat-note { color:#89948d;font-size:.72rem;margin-top:1px; }
.section-head { display:flex;justify-content:space-between;align-items:end;margin:1.8rem 0 .8rem; }
.section-title { font:700 1.25rem 'Space Grotesk';letter-spacing:-.4px;color:#17231e; }
.section-note { color:#879189;font-size:.75rem; }
.surface { background:#fff;border:1px solid var(--line);border-radius:17px;padding:20px 21px;height:100%; }
.surface-title { font:700 .98rem 'Space Grotesk';color:#1b2921;margin-bottom:5px; }
.surface-sub { color:#879189;font-size:.77rem;margin-bottom:14px; }
.advice-item { display:flex;gap:11px;padding:12px 0;border-top:1px solid #edf0ec;color:#46534b;font-size:.84rem;line-height:1.5; }
.advice-item:first-of-type { border-top:0; }
.advice-dot { flex:0 0 23px;width:23px;height:23px;border-radius:7px;background:#eff6e4;color:#4a6934;display:grid;place-items:center;font-size:.72rem;font-weight:800; }
.impact-card { background:#eaf2e6;border:1px solid #dce8d6;border-radius:16px;padding:18px 20px;color:#314c37; }
.impact-title { font:700 .95rem 'Space Grotesk';margin-bottom:8px;color:#23402d; }
.impact-line { font-size:.82rem;line-height:1.5;padding:7px 0;border-top:1px solid #d8e4d2; }
.disclaimer { color:#879189;font-size:.7rem;line-height:1.5;padding:18px 0 4px;border-top:1px solid var(--line);margin-top:1.5rem; }
.stButton>button { border-radius:10px; }
[data-testid="stExpander"] { background:white;border:1px solid var(--line);border-radius:12px; }
[data-testid="stMetric"] { background:white;padding:12px;border-radius:12px;border:1px solid var(--line); }
@media(max-width:800px){.block-container{padding:1rem 1rem 2rem}.hero-card{padding:20px}.hero-side{text-align:left;padding-top:18px}.page-title{letter-spacing:-.8px}}
</style>
""", unsafe_allow_html=True)

BASE = "https://air-quality-api.open-meteo.com/v1/air-quality"
GEO = "https://geocoding-api.open-meteo.com/v1/search"


def geocode(place: str) -> Dict[str, Any]:
    r = requests.get(GEO, params={"name": place, "count": 1, "language": "en", "format": "json"}, timeout=15)
    r.raise_for_status()
    results = r.json().get("results", [])
    if not results:
        raise ValueError(f"Couldn't find '{place}'. Try a nearby city or a more specific spelling.")
    return results[0]


def fetch_air_quality(lat: float, lon: float) -> Dict[str, Any]:
    params = {
        "latitude": lat, "longitude": lon,
        "current": "us_aqi,european_aqi,pm2_5,pm10,nitrogen_dioxide,ozone,carbon_monoxide,sulphur_dioxide",
        "hourly": "us_aqi,pm2_5,pm10",
        "forecast_days": 1,
        "timezone": "auto"
    }
    r = requests.get(BASE, params=params, timeout=20)
    r.raise_for_status()
    data = r.json()
    if "current" not in data:
        raise ValueError("The air-quality provider did not return current readings for this location.")
    return data


def aqi_profile(aqi: float):
    if aqi <= 50: return "Good", "good", "Air quality is satisfactory. Most people can enjoy outdoor activities.", "🌿"
    if aqi <= 100: return "Moderate", "moderate", "Air quality is acceptable. Unusually sensitive people may notice mild effects.", "🌤️"
    if aqi <= 150: return "Unhealthy for sensitive groups", "poor", "Sensitive groups should reduce prolonged or heavy outdoor exertion.", "😷"
    if aqi <= 200: return "Unhealthy", "bad", "Everyone may begin to experience health effects. Reduce outdoor exertion.", "⚠️"
    if aqi <= 300: return "Very unhealthy", "bad", "Health alert: avoid prolonged outdoor activity and reduce exposure.", "🚨"
    return "Hazardous", "bad", "Emergency conditions: stay indoors where possible and follow local advisories.", "🆘"


def build_fallback_advice(place: str, current: Dict[str, Any], aqi: float) -> Dict[str, Any]:
    pm25 = current.get("pm2_5") or 0
    pm10 = current.get("pm10") or 0
    level, _, _, _ = aqi_profile(aqi)
    if aqi <= 50:
        outdoor = ["Walk, cycle or use public transport for short trips.", "Choose a park or low-traffic route for outdoor exercise.", "Keep up the habits that protect clean air: avoid unnecessary idling and open burning."]
        indoor = ["Ventilate when outdoor air is clean; close windows during nearby smoke or dust events.", "Wet-mop or damp-dust surfaces to avoid stirring settled dust.", "Avoid incense, smoking and unnecessary aerosol sprays indoors."]
    elif aqi <= 100:
        outdoor = ["Prefer walking or cycling on quieter streets, away from congested roads.", "If you are unusually sensitive, shorten intense outdoor workouts.", "Combine errands into one trip or use shared/public transport."]
        indoor = ["Ventilate during cleaner periods rather than during traffic peaks.", "Use a kitchen exhaust fan while cooking and avoid burning solid fuels.", "Damp-dust floors and keep indoor sources of smoke to a minimum."]
    else:
        outdoor = ["Move strenuous workouts indoors and shorten time beside busy roads.", "For essential outdoor trips, consider a well-fitting N95/FFP2 respirator.", "Delay non-essential trips; choose public transport or carpool rather than several separate vehicle trips."]
        indoor = ["Keep windows and doors closed while outdoor pollution is high; ventilate when readings improve.", "Run a correctly sized HEPA air purifier in the room you use most, if available.", "Avoid candles, incense, smoking, frying and vacuuming that can add or stir particles."]
    if pm25 >= 25:
        indoor.insert(0, "Fine particles (PM2.5) are elevated: prioritize a clean-air room and particle filtration if available.")
    if pm10 >= 50:
        outdoor.append("Dust is a concern: avoid dusty construction corridors and choose cleaner, less exposed routes.")
    impact = [
        "Replacing one short solo-car trip with a walk, cycle or shared ride cuts tailpipe emissions for that journey.",
        "Avoiding idling reduces fuel use and exhaust pollution right where people breathe.",
        "Using efficient cooking and avoiding indoor burning reduces both household exposure and emissions."
    ]
    return {"summary": f"For {place}, the current US AQI is {round(aqi)} ({level}). Your plan should respond to today's measured conditions, not a fixed routine.", "outdoor": outdoor, "indoor": indoor, "sustainable": impact, "caution": "This is general guidance, not a medical diagnosis. Follow local government alerts and your clinician's advice."}


def generate_ai_advice(place: str, current: Dict[str, Any], aqi: float, lifestyle: str, household: str):
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        return None
    prompt = f"""You are BreatheWise, a practical urban air-quality assistant. Create tailored advice using only these readings and user details.
Location: {place}; US AQI: {aqi}; pollutant readings (µg/m³ unless noted): PM2.5={current.get('pm2_5')}, PM10={current.get('pm10')}, NO2={current.get('nitrogen_dioxide')}, O3={current.get('ozone')}, CO={current.get('carbon_monoxide')}, SO2={current.get('sulphur_dioxide')}. Lifestyle: {lifestyle}. Household: {household}.
Return valid JSON only with keys: summary (2 sentences), outdoor (3 short actionable strings), indoor (3 short actionable strings), sustainable (3 short actions, each explaining a plausible direct emissions/air-quality impact), caution (one sentence). Do not invent forecasts, medical claims, or exact percentage reductions. Mention vulnerable groups when relevant. Keep it specific and concise."""
    try:
        r = requests.post("https://api.groq.com/openai/v1/chat/completions", headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}, json={"model": os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile"), "messages": [{"role": "system", "content": "Return only valid JSON. Do not make up environmental measurements."}, {"role": "user", "content": prompt}], "temperature": 0.35}, timeout=35)
        r.raise_for_status()
        content = r.json()["choices"][0]["message"]["content"].strip()
        content = content.removeprefix("```json").removesuffix("```").strip()
        return json.loads(content)
    except Exception:
        return None


def metric(label, value, unit, note):
    st.markdown(f'<div class="metric"><div class="metric-label">{label}</div><div class="metric-value">{value} <span style="font-size:.9rem;font-weight:600">{unit}</span></div><div class="metric-sub">{note}</div></div>', unsafe_allow_html=True)

# ---------- Interface ----------
st.markdown("""<div class="brandline"><div class="brand"><span class="brandmark">✳</span> BREATHEWISE</div><div class="topmeta">URBAN AIR INTELLIGENCE &nbsp;·&nbsp; LIVE DATA</div></div>
<div class="eyebrow">Your city, in real time</div><div class="page-title">Know your air.<br>Make a better day.</div>
<div class="page-sub">A personal clean-air companion for your routines, your home and the city around you.</div>""", unsafe_allow_html=True)

with st.sidebar:
    st.markdown("<div style='font:700 1.2rem Space Grotesk;margin:8px 0 4px'>Your air profile</div><div style='color:#9cac9f;font-size:.8rem;margin-bottom:22px'>Set your location and daily context.</div>", unsafe_allow_html=True)
    place = st.text_input("LOCATION", value="Bhubaneswar", placeholder="Search a city")
    lifestyle = st.selectbox("DAILY ROUTINE", ["Student / campus", "Office commuter", "Work from home", "Outdoor worker", "Family / caregiver"])
    household = st.selectbox("HOME ENVIRONMENT", ["Apartment / flat", "Independent house", "Shared accommodation / hostel", "Other"])
    refresh = st.button("↗  Analyse my air", use_container_width=True)
    st.markdown("<div style='color:#91a196;font-size:.7rem;line-height:1.5;margin-top:14px'>LIVE DATA<br>Open-Meteo · Air Quality API<br><br>Advice is informational and does not replace official health guidance.</div>", unsafe_allow_html=True)

if "air_data" not in st.session_state:
    st.session_state.air_data = None
if refresh or st.session_state.air_data is None:
    if place.strip():
        with st.spinner("Connecting to live air-quality data..."):
            try:
                loc = geocode(place.strip())
                data = fetch_air_quality(loc["latitude"], loc["longitude"])
                st.session_state.air_data = {"location": loc, "data": data, "query": place.strip()}
            except Exception as e:
                st.error(str(e))

if st.session_state.air_data:
    result = st.session_state.air_data
    loc, data = result["location"], result["data"]
    cur = data["current"]
    units = data.get("current_units", {})
    aqi = cur.get("us_aqi")
    if aqi is None:
        st.error("US AQI is unavailable for this location right now. Please try again later.")
        st.stop()
    level, css, description, emoji = aqi_profile(float(aqi))
    timestamp = cur.get("time", "")
    color = "#d2f879" if aqi <= 50 else "#f4d36b" if aqi <= 100 else "#f5a66d" if aqi <= 150 else "#f07878"
    st.markdown(f'''<div class="hero-card"><div class="hero-kicker">CURRENT AIR QUALITY · US AQI</div><div class="hero-number">{round(aqi)}</div><div class="hero-label">{level}</div><div class="hero-desc">{description}</div><div class="hero-side"><span class="status-pill">● LIVE READING</span><div class="hero-location">{loc.get('name')}, {loc.get('country','')}</div><div class="hero-time">{timestamp} · LOCAL TIME</div></div></div>''', unsafe_allow_html=True)

    st.markdown('<div class="section-head"><div class="section-title">The numbers behind your air</div><div class="section-note">Latest provider readings</div></div>', unsafe_allow_html=True)
    c1,c2,c3,c4 = st.columns(4)
    stats = [("FINE PARTICLES · PM2.5", round(cur.get("pm2_5") or 0,1), "µg/m³", "Can travel deep into lungs"), ("COARSE PARTICLES · PM10", round(cur.get("pm10") or 0,1), "µg/m³", "Dust and airborne particles"), ("EUROPEAN AQI", round(cur.get("european_aqi") or 0), "EAQI", "Alternative index scale"), ("OZONE · O₃", round(cur.get("ozone") or 0,1), "µg/m³", "Ground-level pollutant")]
    for col, (label,value,unit,note) in zip([c1,c2,c3,c4],stats):
        with col:
            st.markdown(f'<div class="stat-card"><div class="stat-label">{label}</div><div class="stat-value">{value} <span class="stat-unit">{unit}</span></div><div class="stat-note">{note}</div></div>', unsafe_allow_html=True)

    with st.expander("Explore all measured pollutants"):
        pcols = st.columns(5)
        pollutants = [("Nitrogen dioxide", "nitrogen_dioxide"),("Ozone", "ozone"),("Carbon monoxide", "carbon_monoxide"),("Sulphur dioxide", "sulphur_dioxide"),("PM2.5", "pm2_5")]
        for col,(label,key) in zip(pcols,pollutants):
            val = cur.get(key)
            col.metric(label, f"{val:.2f}" if isinstance(val,(int,float)) else "—", units.get(key,""))

    advice = generate_ai_advice(f"{loc.get('name')}, {loc.get('country')}", cur, float(aqi), lifestyle, household)
    ai_used = advice is not None
    if not advice:
        advice = build_fallback_advice(loc.get("name", place), cur, float(aqi))
    st.markdown('<div class="section-head"><div><div class="eyebrow">Made for your day</div><div class="section-title">Your clean-air playbook</div></div><div class="section-note">' + ("✳ AI PERSONALIZED" if ai_used else "● SMART GUIDANCE") + '</div></div>', unsafe_allow_html=True)
    st.markdown(f'<div class="surface" style="margin-bottom:14px"><div class="eyebrow">THE READOUT</div><div style="font:600 1.05rem Space Grotesk;color:#1d3025;margin-top:8px;line-height:1.5">{advice.get("summary", "")}</div></div>', unsafe_allow_html=True)
    left,right = st.columns(2, gap="large")
    with left:
        st.markdown('<div class="surface"><div class="surface-title">01 / Outside, smarter</div><div class="surface-sub">Lower-exposure routines and cleaner ways to move.</div>', unsafe_allow_html=True)
        for i,item in enumerate(advice.get("outdoor",[]),1):
            st.markdown(f'<div class="advice-item"><span class="advice-dot">{i:02}</span><span>{item}</span></div>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)
    with right:
        st.markdown('<div class="surface"><div class="surface-title">02 / A healthier home</div><div class="surface-sub">Practical indoor air-quality improvements.</div>', unsafe_allow_html=True)
        for i,item in enumerate(advice.get("indoor",[]),1):
            st.markdown(f'<div class="advice-item"><span class="advice-dot">{i:02}</span><span>{item}</span></div>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('<div class="section-head"><div><div class="eyebrow">Small choices, wider impact</div><div class="section-title">Cleaner choices. Measurable direction.</div></div></div>', unsafe_allow_html=True)
    impact_html = '<div class="impact-card"><div class="impact-title">03 / Sustainable swaps</div>' + ''.join(f'<div class="impact-line">↗ &nbsp;{item}</div>' for item in advice.get("sustainable",[])) + '</div>'
    st.markdown(impact_html, unsafe_allow_html=True)
    if advice.get("caution"):
        st.caption("Safety note · " + advice["caution"])

    st.markdown('<div class="section-head"><div><div class="eyebrow">Look ahead</div><div class="section-title">How your air may shift</div></div><div class="section-note">Next available hourly outlook</div></div>', unsafe_allow_html=True)
    hourly = data.get("hourly", {})
    times = hourly.get("time", [])[:12]
    values = hourly.get("us_aqi", [])[:12]
    if times and values:
        import pandas as pd
        chart = pd.DataFrame({"Local time": pd.to_datetime(times), "US AQI": values}).set_index("Local time")
        st.line_chart(chart, height=220, color="#6b963e")
        st.caption("Forecast values supplied by Open-Meteo. Conditions can change throughout the day.")
    st.markdown('<div class="disclaimer">DATA & METHODOLOGY &nbsp;·&nbsp; Open-Meteo Air Quality API and Geocoding API. AQI is an index, not a pollutant concentration. This assistant provides general information only; follow official local advisories and professional medical advice.</div>', unsafe_allow_html=True)
else:
    st.markdown('<div class="surface"><div class="eyebrow">Ready when you are</div><div class="section-title" style="margin:8px 0">Start with your city.</div><div class="surface-sub">Choose a location in the left panel and analyse its latest available air-quality readings. BreatheWise will translate the data into practical actions for your routine and home.</div></div>', unsafe_allow_html=True)

st.markdown("<div style='text-align:center;color:#9aa49d;font: .68rem DM Mono;padding:26px 0 8px;letter-spacing:.8px'>BREATHEWISE &nbsp;·&nbsp; PROMPTWARS CHALLENGE 06</div>", unsafe_allow_html=True)
