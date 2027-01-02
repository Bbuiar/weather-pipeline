import duckdb

query = """
WITH ranked AS (
    SELECT
        *,
        ROW_NUMBER() OVER (
            PARTITION BY city, time
            ORDER BY ingestion_date DESC
        ) AS row_num
    FROM 'data/clean/*/*.parquet'
)
SELECT city, time, precipitation_sum, ingestion_date
FROM ranked
WHERE row_num = 1
ORDER BY city, time
"""

duckdb.sql(query).show(max_rows=50)