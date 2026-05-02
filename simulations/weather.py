# simulations/weather.py

import httpx

GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
WEATHER_URL = "https://api.open-meteo.com/v1/forecast"


def get_coordinates(city: str) -> tuple[float, float]:
    response = httpx.get(GEOCODING_URL, params={"name": city, "count": 1, "language": "es"})
    response.raise_for_status()
    data = response.json()

    if not data.get("results"):
        raise ValueError(f"Ciudad '{city}' no encontrada.")

    result = data["results"][0]
    return result["latitude"], result["longitude"]


def get_weather_params(city: str) -> dict:
    lat, lon = get_coordinates(city)

    response = httpx.get(WEATHER_URL, params={
        "latitude": lat,
        "longitude": lon,
        "current": "temperature_2m,relative_humidity_2m,wind_speed_10m",
    })
    response.raise_for_status()
    data = response.json()

    current = data["current"]
    temperature = current["temperature_2m"]
    humidity = current["relative_humidity_2m"]
    wind_speed = current["wind_speed_10m"]

    p = round(0.02 + (humidity / 100) * 0.08, 4)

    temp_factor = max(0.0, (temperature - 10) / 90)
    wind_factor = min(1.0, wind_speed / 100)
    f = round(0.001 + temp_factor * 0.005 + wind_factor * 0.004, 6)

    return {
        "city": city,
        "latitude": lat,
        "longitude": lon,
        "temperature": temperature,
        "humidity": humidity,
        "wind_speed": wind_speed,
        "p": p,
        "f": f,
    }