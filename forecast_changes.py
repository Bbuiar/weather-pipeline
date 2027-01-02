import duckdb

query = """
WITH data AS (
    SELECT
        city,
        time,
        ingestion_date,
        precipitation_sum,
        temperature_2m_max,
        LAG(precipitation_sum) OVER (
            PARTITION BY city, time
            ORDER BY ingestion_date ASC
        ) AS prev_precipitation_sum,
        LAG(temperature_2m_max) OVER (
            PARTITION BY city, time
            ORDER BY ingestion_date ASC
        ) AS prev_temperature_2m_max
    FROM 'data/clean/*/*.parquet'
)

SELECT
    city,
    time,
    ingestion_date,
    precipitation_sum,
    prev_precipitation_sum,
    ROUND(precipitation_sum - prev_precipitation_sum, 2) AS precipitation_change,
    temperature_2m_max,    
    prev_temperature_2m_max,
    ROUND(temperature_2m_max - prev_temperature_2m_max, 2) AS temperature_change
FROM
    data
WHERE
    prev_precipitation_sum IS NOT NULL OR prev_temperature_2m_max IS NOT NULL
ORDER BY
    ABS(precipitation_sum - prev_precipitation_sum) DESC   
"""

duckdb.sql(query).show(max_rows=50)