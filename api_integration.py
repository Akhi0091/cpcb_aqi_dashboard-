import requests
from aqi_project import calculate_overall_aqi

CITIES = {
    "Patna": (25.5941, 85.1376),
    "Delhi": (28.6139, 77.2090),
    "Mumbai": (19.0760, 72.8777),
    "Kolkata": (22.5726, 88.3639),
    "Bengaluru": (12.9716, 77.5946),
}

API_URL = "https://air-quality-api.open-meteo.com/v1/air-quality"


def _to_float(val):
    if val is None:
        return None
    try:
        return float(val)
    except (ValueError, TypeError):
        return None


def fetch_city_data(city):
    if city not in CITIES:
        raise ValueError(f"City '{city}' not found")

    latitude, longitude = CITIES[city]
    params = {
        "latitude": latitude,
        "longitude": longitude,
        "current": (
            "pm2_5,pm10,nitrogen_dioxide,"
            "ozone,carbon_monoxide,sulphur_dioxide"
        ),
        "timezone": "Asia/Kolkata",
    }

    response = requests.get(API_URL, params=params, timeout=20)
    response.raise_for_status()

    current = response.json().get("current", {})

    co_ug = _to_float(current.get("carbon_monoxide"))
    co_mg = round(co_ug / 1000.0, 3) if co_ug is not None else None

    readings = {
        "PM2.5": _to_float(current.get("pm2_5")),
        "PM10": _to_float(current.get("pm10")),
        "NO2": _to_float(current.get("nitrogen_dioxide")),
        "O3": _to_float(current.get("ozone")),
        "CO": co_mg,
        "SO2": _to_float(current.get("sulphur_dioxide")),
        "NH3": None,
        "Pb": None,
    }

    return readings


def get_city_aqi(city):
    try:
        readings = fetch_city_data(city)
        result = calculate_overall_aqi(readings)

        return {
            "city": city,
            "readings": readings,
            "result": result,
        }

    except (requests.RequestException, ValueError) as error:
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

    
            
