import json
import requests
import pandas as pd
from datetime import datetime, timezone
from pathlib import Path

URL = "https://api.open-meteo.com/v1/forecast"


def fetch_weather(latitude, longitude):
    params = {
        "latitude": latitude,
        "longitude": longitude,
        "daily": "temperature_2m_max,precipitation_sum",
        "timezone": "auto",
    }
    response = requests.get(URL, params=params, timeout=30)
    response.raise_for_status()
    return response.json()


cities = {
    "bogota": (4.71, -74.07),
    "lisbon": (38.72, -9.14),
    "miami": (25.76, -80.19),
}

tables = []
failed_cities = []

run_at = datetime.now(timezone.utc)
today = run_at.date().isoformat()
run_id = run_at.strftime("%Y%m%dT%H%M%SZ")
raw_dir = Path("data/raw") / today
output_dir = Path("data/clean") / today
raw_dir.mkdir(parents=True, exist_ok=True)
output_dir.mkdir(parents=True, exist_ok=True)

for city, coordinates in cities.items():
    try:
        weather = fetch_weather(*coordinates)
    except requests.RequestException as error:
        print(f"Failed to fetch {city}: {error}")
        failed_cities.append(city)
        continue

    raw_path = raw_dir / f"{city}_{run_id}.json"
    raw_path.write_text(json.dumps(weather), encoding="utf-8")
    table = pd.DataFrame(weather["daily"])
    table["city"] = city
    table["ingestion_date"] = today
    table["ingested_at"] = run_at
    table.to_parquet(output_dir / f"{city}.parquet", index=False)
    tables.append(table)

if not tables:
    raise SystemExit("No cities were collected.")

result = pd.concat(tables, ignore_index=True)
print(result)

if failed_cities:
    raise SystemExit(f"Incomplete run. Failed cities: {', '.join(failed_cities)}")