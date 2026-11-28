"""Offline regression checks for BreatheWise AQI and recommendation logic."""
from backend.main import aqi_profile, build_fallback_advice


def test_aqi_bands():
    assert aqi_profile(25)["label"] == "Good"
    assert aqi_profile(75)["label"] == "Moderate"
    assert aqi_profile(125)["label"] == "Unhealthy for sensitive groups"
    assert aqi_profile(175)["label"] == "Unhealthy"
    assert aqi_profile(250)["label"] == "Very unhealthy"
    assert aqi_profile(350)["label"] == "Hazardous"


def test_high_pm25_adds_clean_air_guidance():
    advice = build_fallback_advice("Test City", {"pm2_5": 55, "pm10": 30}, 160)
    assert any("PM2.5" in item for item in advice["indoor"])
    assert len(advice["outdoor"]) >= 3
    assert len(advice["sustainable"]) >= 3


if __name__ == "__main__":
    test_aqi_bands()
    test_high_pm25_adds_clean_air_guidance()
    print("All offline logic checks passed.")
