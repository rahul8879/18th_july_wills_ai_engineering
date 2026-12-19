import requests
import logging

from mcp.server.fastmcp import FastMCP
mcp = FastMCP("WeatherAssistance")

OPENWEATHERMAP_API_KEY = ""
## tool1 :

@mcp.tool()
def get_weather(locations:str):
     """
        Fetches the current weather for a specified location using the OpenWeatherMap API.

        Args:
            location: The city name and optional country code (e.g., "London,uk").

        Returns:
            A dictionary containing weather information or an error message.
    """
     base_url = "http://api.openweathermap.org/data/2.5/weather"
     params = {
            "q": locations,
            "appid": OPENWEATHERMAP_API_KEY,
            "units": "metric"
        }
     
     try:
            response = requests.get(base_url, params=params)
            data = response.json()
            # print()
            # extracting relevent weather informntions
            weather_description = data["weather"][0]["description"]
            temperature = data["main"]["temp"]
            feels_like = data["main"]["feels_like"]
            humidity = data["main"]["humidity"]
            wind_speed = data["wind"]["speed"]

            return {
                "location": data["name"],
                "weather": weather_description,
                "temperature_celsius": f"{temperature}°C",
                "feels_like_celsius": f"{feels_like}°C",
                "humidity": f"{humidity}%",
                "wind_speed_mps": f"{wind_speed} m/s"
            }
            

     except requests.exceptions.RequestException as e:
                logging.error(f"Error fetching weather data: {e}")
                return {"error": "Unable to fetch weather data. Please try again later."}
     



@mcp.tool()
def get_forecast(location: str, days: int = 3) -> dict:
    """
    Fetches a multi-day weather forecast for a specified location.

    Args:
        location: The city name and optional country code (e.g., "Mumbai,in").
        days: Number of days to forecast (1-5, default 3).

    Returns:
        A dictionary with a list of forecast entries or an error message.
    """
    days = max(1, min(days, 5))
    base_url = "http://api.openweathermap.org/data/2.5/forecast"
    params = {"q": location, "appid": OPENWEATHERMAP_API_KEY, "units": "metric"}

    try:
        response = requests.get(base_url, params=params)
        response.raise_for_status()
        data = response.json()

        # OWM returns data in 3-hour steps; take the midday entry for each requested day
        daily = []
        seen_dates = set()
        for entry in data["list"]:
            date_str = entry["dt_txt"].split(" ")[0]
            time_str = entry["dt_txt"].split(" ")[1]
            if date_str not in seen_dates and time_str == "12:00:00":
                seen_dates.add(date_str)
                daily.append({
                    "date": date_str,
                    "temperature_celsius": f"{entry['main']['temp']}°C",
                    "weather": entry["weather"][0]["description"]
                })
            if len(daily) >= days:
                break

        return {"location": data["city"]["name"], "forecast": daily}
    except requests.exceptions.HTTPError as http_err:
        if response.status_code == 404:
            return {"error": f"Could not find forecast data for '{location}'."}
        return {"error": f"An HTTP error occurred: {http_err}"}
    except Exception as e:
        return {"error": f"An unexpected error occurred: {e}"}









# @mcp.tool()
# def dummy_tool(x):
#     return {x:'nothing'}


# @mcp.tool()
# def dummy_2(x):
#     y = int(x)**2
#     return y


if __name__=="__main__":
    mcp.run(transport="stdio")