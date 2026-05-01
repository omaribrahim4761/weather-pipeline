import sqlite3
import logging

logger = logging.getLogger(__name__)


def build_monthly_summary(conn: sqlite3.Connection):
    """
    Aggregate raw_weather into monthly_summary.
    Runs as an upsert so re-running is always safe.
    """
    conn.execute("""
        INSERT INTO monthly_summary
            (city, year_month, avg_temp, min_temp, max_temp, avg_humidity, total_precip)
        SELECT
            city,
            strftime('%Y-%m', timestamp)  AS year_month,
            ROUND(AVG(temp_c), 2)         AS avg_temp,
            ROUND(MIN(temp_c), 2)         AS min_temp,
            ROUND(MAX(temp_c), 2)         AS max_temp,
            ROUND(AVG(humidity), 2)       AS avg_humidity,
            ROUND(SUM(precip_mm), 2)      AS total_precip
        FROM raw_weather
        GROUP BY city, strftime('%Y-%m', timestamp)
        ON CONFLICT(city, year_month) DO UPDATE SET
            avg_temp     = excluded.avg_temp,
            min_temp     = excluded.min_temp,
            max_temp     = excluded.max_temp,
            avg_humidity = excluded.avg_humidity,
            total_precip = excluded.total_precip
    """)
    conn.commit()
    logger.info("Monthly summaries updated.")