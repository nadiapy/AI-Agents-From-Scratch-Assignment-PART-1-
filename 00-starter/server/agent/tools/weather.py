import httpx
from pydantic import BaseModel, Field

from agent.tools.tool import Tool

# WMO weather interpretation codes
WEATHER_CODES = {
    0: "Clear sky",
    1: "Mainly clear",
    2: "Partly cloudy",
    3: "Overcast",
    45: "Fog",
    48: "Depositing rime fog",
    51: "Light drizzle",
    53: "Moderate drizzle",
    55: "Dense drizzle",
    61: "Slight rain",
    63: "Moderate rain",
    65: "Heavy rain",
    71: "Slight snow",
    73: "Moderate snow",
    75: "Heavy snow",
    80: "Slight rain showers",
    81: "Moderate rain showers",
    82: "Violent rain showers",
    95: "Thunderstorm",
    96: "Thunderstorm with slight hail",
    99: "Thunderstorm with heavy hail",
}


class WeatherArgs(BaseModel):
    city: str = Field(
        description="The name of the city to get the current weather for (e.g. 'Lahore', 'London', 'New York')."
    )


def get_weather(args: WeatherArgs) -> str:
    try:
        geo_resp = httpx.get(
            "https://geocoding-api.open-meteo.com/v1/search",
            params={"name": args.city, "count": 1, "format": "json"},
            timeout=10,
        )
        geo_resp.raise_for_status()
        results = geo_resp.json().get("results")
        if not results:
            return f"Could not find a city named '{args.city}'."

        place = results[0]
        lat, lon = place["latitude"], place["longitude"]
        location = f"{place['name']}, {place.get('country', '')}".strip(", ")

        weather_resp = httpx.get(
            "https://api.open-meteo.com/v1/forecast",
            params={
                "latitude": lat,
                "longitude": lon,
                "current": "temperature_2m,relative_humidity_2m,apparent_temperature,weather_code,wind_speed_10m",
            },
            timeout=10,
        )
        weather_resp.raise_for_status()
        current = weather_resp.json()["current"]

        temp = current["temperature_2m"]
        feels_like = current["apparent_temperature"]
        humidity = current["relative_humidity_2m"]
        wind = current["wind_speed_10m"]
        condition = WEATHER_CODES.get(current["weather_code"], "Unknown")

        return (
            f"{location}: {temp}°C (feels like {feels_like}°C), "
            f"{condition}, humidity {humidity}%, wind {wind} km/h"
        )
    except httpx.HTTPError as err:
        return f"Failed to fetch weather for '{args.city}': {err}"


weather_tool = Tool(
    name="get_weather",
    description="Get the current live weather (temperature, condition, humidity, wind) for a given city.",
    args=WeatherArgs,
    execute=get_weather,
)
