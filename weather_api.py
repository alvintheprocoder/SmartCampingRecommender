from dotenv import load_dotenv
import os
import requests

# Load API key from .env file
load_dotenv()
API_KEY = os.getenv("OWM_API_KEY").strip()

def get_weather_forecast(city):
    """
    Fetch 5-day weather forecast from OpenWeatherMap for a given city.
    Returns average temperature and probability of rain.
    """
    url = f"http://api.openweathermap.org/data/2.5/forecast?q={city}&appid={API_KEY}&units=metric"
    res = requests.get(url)
    data = res.json()

    # Handle invalid responses
    if data.get("cod") != "200":
        raise Exception(f"API error: {data}")

    temps = [entry["main"]["temp"] for entry in data["list"]]
    avg_temp = sum(temps) / len(temps)
    rain_prob = sum(1 for entry in data["list"] if "rain" in entry) / len(data["list"])

    return {
        "city": city,
        "avg_temp_c": round(avg_temp, 1),
        "rain_prob": round(rain_prob, 2)
    }

if __name__ == "__main__":
    city = input("Enter your trip city: ").strip()
    if not city:
        city = "London"
        print("No city entered, using default: London")

    print("\nFetching weather data...\n")
    weather = get_weather_forecast(city)
    print(weather)


