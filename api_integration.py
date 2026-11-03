
import requests

from aqi_project import calculate_overall_aqi

# Indian cities and their coordinates
CITIES = {
    "Patna": (25.5941, 85.1376),
    "Delhi": (28.6139, 77.2090),
    "Mumbai": (19.0760, 72.8777),
    "Kolkata": (22.5726, 88.3639),
    "Bengaluru": (12.9716, 77.5946)
}

API_URL = "https://air-quality-api.open-meteo.com/v1/air-quality"


def fetch_city_data(city):

    if city not in CITIES:
        raise ValueError("City not found")

    latitude, longitude = CITIES[city]

    params = {
        "latitude": latitude,
        "longitude": longitude,
        "current": (
            "pm2_5,pm10,nitrogen_dioxide,"
            "ozone,carbon_monoxide,sulphur_dioxide"
        ),
        "timezone": "Asia/Kolkata"
    }

    response = requests.get(
        API_URL,
        params=params,
        timeout=20
    )

    response.raise_for_status()

    current = response.json().get("current", {})

    # Convert API data into engine input format
    readings = {
        "PM2.5": current.get("pm2_5"),
        "PM10": current.get("pm10"),
        "NO2": current.get("nitrogen_dioxide"),
        "O3": current.get("ozone"),
        "CO": current.get("carbon_monoxide"),
        "SO2": current.get("sulphur_dioxide"),
        "NH3": None,
        "Pb": None
    }

    return readings


def get_city_aqi(city):

    try:
        readings = fetch_city_data(city)

        # Send API readings to teammate's AQI engine
        result = calculate_overall_aqi(readings)

        return {
            "city": city,
            "readings": readings,
            "result": result
        }

    except requests.RequestException as error:
        return {"city": city, "error": str(error)}


if __name__ == "__main__":

    for city in CITIES:

        data = get_city_aqi(city)

        print("\n----------------------")
        print("City:", city)

        if "error" in data:
            print("Error:", data["error"])
        else:
            print("Pollutant Data:", data["readings"])
            print("AQI Result:", data["result"])
