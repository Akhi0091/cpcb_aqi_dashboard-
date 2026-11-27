import requests
from getpass import getpass

RESOURCE_ID = "3b01bcb8-0b14-4abf-b6f2-c1bfd384ba69"

API_KEY = getpass("Enter your Data.gov.in API Key: ")

url = f"https://api.data.gov.in/resource/{RESOURCE_ID}"

params = {
    "api-key": API_KEY,
    "format": "json",
    "limit": 10
}

try:
    response = requests.get(url, params=params, timeout=30)

    print("Status Code:", response.status_code)

    response.raise_for_status()

    data = response.json()

    print("Total Records:", data.get("total"))
    print("First Record:", data.get("records", [])[:1])

except requests.exceptions.RequestException as error:
    print("API Connection Error:", error)

except ValueError:
    print("Response JSON format is invalid.")
