# Weather Pipeline

This project extracts weather forecasts from the Open-Meteo API, stores them in raw and clean layers, and validates them before saving.

## Data flow

1. `extract.py` calls the API and saves each response as a raw JSON file. Raw files are never changed.
2. `transform.py` reads the latest raw file for each city and day, validates it, and saves a clean Parquet table.

## How to run

You need Git and [uv](https://docs.astral.sh/uv/).

```bash
git clone https://github.com/Bbuiar/weather-pipeline.git
cd weather-pipeline
uv sync
uv run extract.py
uv run transform.py
```

Run the tests:

```bash
uv run pytest
```

## Error handling

- Temporary API errors are retried up to three times.
- If one city fails, the others are still saved and the run ends with an error.
- Invalid data stops the run before it reaches the clean layer.