import json
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

RAW_DIR = Path("data/raw")
CLEAN_DIR = Path("data/clean")

def validate(table, city):
    errors = []

    if len(table) != 7:
        errors.append(f"expected 7 rows, got {len(table)}")
    if table["time"].duplicated().any():
        errors.append("duplicate dates")
    if table.isna().any().any():
        errors.append("missing values")
    if (table["precipitation_sum"] < 0).any():
        errors.append("negative precipitation")

    if errors:
        raise ValueError(f"{city}: {'; '.join(errors)}")

def main():
    # 1. Find the latest raw file for each city and day
    latest_files = {}

    for path in sorted(RAW_DIR.glob("*/*.json")):
        ingestion_date = path.parent.name
        city, run_id = path.stem.rsplit("_", 1)
        latest_files[(ingestion_date, city)] = (path, run_id)

    # 2. Turn each file into a clean table
    for (ingestion_date, city), (path, run_id) in latest_files.items():
        weather = json.loads(path.read_text(encoding="utf-8"))

        table = pd.DataFrame(weather["daily"])          # the three lists from the JSON
        table["city"] = city                # the city name
        table["ingestion_date"] = ingestion_date      # the ingestion date
        table["ingested_at"] = datetime.strptime(
            run_id, "%Y%m%dT%H%M%SZ"
        ).replace(tzinfo=timezone.utc)

        output_dir = CLEAN_DIR / ingestion_date
        output_dir.mkdir(parents=True, exist_ok=True)
        validate(table, city)
        table.to_parquet(output_dir / f"{city}.parquet", index=False)
        print(f"Saved {city} ({ingestion_date}): {len(table)} rows")
# 1. Find the latest raw file for each city and day
latest_files = {}

for path in sorted(RAW_DIR.glob("*/*.json")):
    ingestion_date = path.parent.name
    city, run_id = path.stem.rsplit("_", 1)
    latest_files[(ingestion_date, city)] = (path, run_id)

# 2. Turn each file into a clean table
for (ingestion_date, city), (path, run_id) in latest_files.items():
    weather = json.loads(path.read_text(encoding="utf-8"))

    table = pd.DataFrame(weather["daily"])          # the three lists from the JSON
    table["city"] = city                # the city name
    table["ingestion_date"] = ingestion_date      # the ingestion date
    table["ingested_at"] = datetime.strptime(
        run_id, "%Y%m%dT%H%M%SZ"
    ).replace(tzinfo=timezone.utc)

    output_dir = CLEAN_DIR / ingestion_date
    output_dir.mkdir(parents=True, exist_ok=True)
    validate(table, city)
    table.to_parquet(output_dir / f"{city}.parquet", index=False)
    print(f"Saved {city} ({ingestion_date}): {len(table)} rows")

if __name__ == "__main__":
    main()