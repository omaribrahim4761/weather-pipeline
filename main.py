import logging
from datetime import datetime

from config import CITIES, DB_PATH, INITIAL_DAYS
from pipeline.ingest import fetch_weather, get_date_range
from pipeline.validate import validate
from pipeline.store import get_connection, get_watermark, update_watermark, safe_insert_weather, log_quarantine
from pipeline.summarize import build_monthly_summary

logging.basicConfig(level=logging.INFO, format="%(asctime)s — %(message)s")
logger = logging.getLogger(__name__)


def run_pipeline():
    logger.info("===== Pipeline started =====")
    conn = get_connection(DB_PATH)

    for city in CITIES:
        logger.info(f"Processing: {city['name']}")

        # Step 1: figure out what date range to fetch
        watermark = get_watermark(conn, city["name"])
        start_date, end_date = get_date_range(watermark, INITIAL_DAYS)

        if start_date > end_date:
            logger.info(f"{city['name']} is already up to date. Skipping.")
            continue

        logger.info(f"Fetching {start_date} → {end_date}")

        # Step 2: fetch from API
        df = fetch_weather(city, start_date, end_date)

        # Step 3: validate
        clean_df, bad_df = validate(df)

        # Step 4: log bad rows to quarantine
        for _, row in bad_df.iterrows():
            log_quarantine(conn, row["city"], str(row["timestamp"]), row.get("reason", "unknown"))

        # Step 5: insert clean rows
        inserted = safe_insert_weather(conn, clean_df)
        logger.info(f"{city['name']}: {inserted} new rows inserted")

        # Step 6: update watermark to latest timestamp
        if not clean_df.empty:
            latest = str(clean_df["timestamp"].max())
            update_watermark(conn, city["name"], latest)

    # Step 7: rebuild monthly summaries
    build_monthly_summary(conn)

    conn.close()
    logger.info("===== Pipeline finished =====")


if __name__ == "__main__":
    run_pipeline()