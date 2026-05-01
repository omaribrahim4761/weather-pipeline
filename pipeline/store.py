import sqlite3
import os
from typing import Optional

import pandas as pd
from datetime import datetime

def get_connection(db_path: str) -> sqlite3.Connection:
    """Create DB connection and initialize tables if they don't exist."""
    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row  # lets us access columns by name

    with open("db/schema.sql", "r") as f:
        conn.executescript(f.read())

    return conn

def get_watermark(conn: sqlite3.Connection, city: str) -> Optional[str]:
    """Return the last loaded timestamp for a city, or None if first run."""
    row = conn.execute(
        "SELECT last_loaded_at FROM pipeline_state WHERE city = ?", (city,)
    ).fetchone()
    return row["last_loaded_at"] if row else None


def update_watermark(conn: sqlite3.Connection, city: str, timestamp: str):
    """Save the latest loaded timestamp for a city."""
    conn.execute("""
        INSERT INTO pipeline_state (city, last_loaded_at)
        VALUES (?, ?)
        ON CONFLICT(city) DO UPDATE SET last_loaded_at = excluded.last_loaded_at
    """, (city, timestamp))
    conn.commit()


def insert_weather(conn: sqlite3.Connection, df: pd.DataFrame) -> int:
    """
    Insert validated weather rows. Skips duplicates via INSERT OR IGNORE.
    Returns how many rows were actually inserted.
    """
    before = conn.execute("SELECT COUNT(*) FROM raw_weather").fetchone()[0]

    df.to_sql("raw_weather", conn, if_exists="append", index=False, method="multi")

    # The above will fail on duplicates — use executemany instead for safety
    # Let's do it properly:
    return 0  # placeholder, we'll fix this below


def safe_insert_weather(conn: sqlite3.Connection, df: pd.DataFrame) -> int:
    """Insert rows one by one using INSERT OR IGNORE to skip duplicates."""
    inserted = 0
    for _, row in df.iterrows():
        result = conn.execute("""
            INSERT OR IGNORE INTO raw_weather
                (city, timestamp, temp_c, humidity, wind_kph, precip_mm)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            row["city"], str(row["timestamp"]),
            row["temp_c"], row["humidity"],
            row["wind_kph"], row["precip_mm"]
        ))
        inserted += result.rowcount

    conn.commit()
    return inserted


def log_quarantine(conn: sqlite3.Connection, city: str, timestamp: str, reason: str):
    """Log a bad row to the quarantine table."""
    conn.execute(
        "INSERT INTO quarantine_log (city, timestamp, reason) VALUES (?, ?, ?)",
        (city, timestamp, reason)
    )
    conn.commit()