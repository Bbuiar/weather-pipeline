import pandas as pd
import pytest

from transform import validate


def make_table():
    return pd.DataFrame({
        "time": [f"2026-12-{day}" for day in range(20, 27)],
        "temperature_2m_max": [20.0] * 7,
        "precipitation_sum": [1.0] * 7,
    })


def test_valid_table_passes():
    validate(make_table(), "bogota")


def test_negative_precipitation_fails():
    table = make_table()
    table.loc[0, "precipitation_sum"] = -5.0

    with pytest.raises(ValueError, match="negative precipitation"):
        validate(table, "bogota")

def test_duplicate_dates_fails():
    table = make_table()
    table.loc[0, "time"] = table.loc[1, "time"]  # Create a duplicate date

    with pytest.raises(ValueError, match="duplicate dates"):
        validate(table, "bogota")

def test_missing_values():
    table = make_table()
    table.loc[0, "precipitation_sum"] = None

    with pytest.raises(ValueError, match="missing values"):
        validate(table, "bogota")