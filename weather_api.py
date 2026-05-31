import json
import urllib.request
import urllib.error
from datetime import datetime

CACHE_FILE = None  # set dynamically in __init__.py context


def fetch_weather(city, api_key=None):
    if not api_key:
        return _mock_weather(city)

    try:
        url = (
            f"https://api.openweathermap.org/data/2.5/weather"
            f"?q={city}&appid={api_key}&units=metric"
        )
        req = urllib.request.Request(url, headers={"User-Agent": "StarbucksAnalytics/1.0"})
        with urllib.request.urlopen(req, timeout=5) as resp:
            data = json.loads(resp.read().decode())
            return {
                "city": city.title(),
                "temperature": data["main"]["temp"],
                "condition": data["weather"][0]["main"].lower(),
                "humidity": data["main"]["humidity"],
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M"),
            }
    except (urllib.error.URLError, KeyError, json.JSONDecodeError):
        return _mock_weather(city)


def _mock_weather(city):
    mock_data = {
        "seoul": (22, "sunny", 55),
        "busan": (25, "hot", 70),
        "incheon": (18, "cloudy", 60),
        "daegu": (20, "rainy", 80),
    }
    temp, cond, hum = mock_data.get(city.lower(), (20, "sunny", 50))
    return {
        "city": city.title(),
        "temperature": temp,
        "condition": cond,
        "humidity": hum,
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "note": "mock data (no API key provided)",
    }


def get_weather_impact_insight(weather_data):
    cond = weather_data["condition"]
    temp = weather_data["temperature"]
    insights = {
        "sunny": "🌤 Sunny weather — high demand for Frappuccino & Iced Americano",
        "hot": "🔥 Hot conditions — cold beverages likely to spike",
        "cloudy": "☁️ Cloudy — balanced demand across hot & cold drinks",
        "rainy": "🌧 Rainy — customers prefer hot lattes & cappuccinos",
    }
    base = insights.get(cond, "Mixed conditions — monitor sales patterns")
    if temp > 25:
        base += " | Temp > 25°C: recommend promoting cold drinks"
    elif temp < 15:
        base += " | Temp < 15°C: recommend promoting hot beverages"
    return base
