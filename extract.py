import json
import requests
from datetime import datetime, timezone
from pathlib import Path
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

URL = "https://api.open-meteo.com/v1/forecast"

retry = Retry(
    total=3,
    backoff_factor=1,
    status_forcelist=[429, 500, 502, 503, 504],
)
session = requests.Session()
session.mount("https://", HTTPAdapter(max_retries=retry))

def fetch_weather(latitude, longitude):
    params = {
        "latitude": latitude,
        "longitude": longitude,
        "daily": "temperature_2m_max,precipitation_sum",
        "timezone": "auto",
    }
    response = session.get(URL, params=params, timeout=30)
    response.raise_for_status()
    return response.json()


cities = {
    "bogota": (4.71, -74.07),
    "lisbon": (38.72, -9.14),
    "miami": (25.76, -80.19),
}

failed_cities = []

run_at = datetime.now(timezone.utc)
today = run_at.date().isoformat()
run_id = run_at.strftime("%Y%m%dT%H%M%SZ")
raw_dir = Path("data/raw") / today
raw_dir.mkdir(parents=True, exist_ok=True)

for city, coordinates in cities.items():
    try:
        weather = fetch_weather(*coordinates)
    except requests.RequestException as error:
        print(f"Failed to fetch {city}: {error}")
        failed_cities.append(city)
        continue

    raw_path = raw_dir / f"{city}_{run_id}.json"
    raw_path.write_text(json.dumps(weather), encoding="utf-8")
    print(f"Saved raw file: {raw_path.name}")

if len(failed_cities) == len(cities):
    raise SystemExit("No cities were collected.")

if failed_cities:
    raise SystemExit(f"Incomplete run. Failed cities: {', '.join(failed_cities)}")