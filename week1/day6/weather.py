import sys

import requests

GEOCODE_URL = "https://geocoding-api.open-meteo.com/v1/search"
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"


def find_city(name):
    response = requests.get(
        GEOCODE_URL,
        params={"name": name, "count": 1, "language": "en", "format": "json"},
        timeout=10,
    )
    response.raise_for_status()
    data = response.json()
    results = data.get("results")
    if not results:
        return None
    return results[0]


def get_weather(latitude, longitude):
    response = requests.get(
        FORECAST_URL,
        params={
            "latitude": latitude,
            "longitude": longitude,
            "current": "temperature_2m,relative_humidity_2m,apparent_temperature,wind_speed_10m",
            "timezone": "auto",
        },
        timeout=10,
    )
    response.raise_for_status()
    return response.json()


def main():
    if len(sys.argv) > 1:
        city_name = " ".join(sys.argv[1:])
    else:
        city_name = input("City: ").strip()

    if city_name == "":
        print("Please enter a city name.")
        return

    try:
        city = find_city(city_name)
        if city is None:
            print(f"Could not find a city called '{city_name}'.")
            return
        data = get_weather(city["latitude"], city["longitude"])
    except requests.exceptions.Timeout:
        print("The weather service took too long to answer. Try again.")
        return
    except requests.exceptions.ConnectionError:
        print("Could not connect. Check your internet connection.")
        return
    except requests.exceptions.RequestException as error:
        print(f"Request failed: {error}")
        return

    current = data["current"]
    place = f"{city['name']}, {city.get('country', '')}"

    print(f"\nWeather in {place}")
    print("-" * 30)
    print(f"{'Temperature:':<16}{current['temperature_2m']} °C")
    print(f"{'Feels like:':<16}{current['apparent_temperature']} °C")
    print(f"{'Humidity:':<16}{current['relative_humidity_2m']} %")
    print(f"{'Wind speed:':<16}{current['wind_speed_10m']} km/h")
    print(f"{'Time:':<16}{current['time']}")
    print("\nWeather data by Open-Meteo.com")


if __name__ == "__main__":
    main()