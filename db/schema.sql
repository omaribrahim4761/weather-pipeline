-- Stores every hourly weather record
CREATE TABLE IF NOT EXISTS raw_weather (
    city        TEXT    NOT NULL,
    timestamp   TEXT    NOT NULL,
    temp_c      REAL,
    humidity    REAL,
    wind_kph    REAL,
    precip_mm   REAL,
    PRIMARY KEY (city, timestamp)  -- prevents duplicate records
);

-- Tracks the last loaded timestamp per city (our watermark)
CREATE TABLE IF NOT EXISTS pipeline_state (
    city            TEXT PRIMARY KEY,
    last_loaded_at  TEXT NOT NULL
);

-- Stores bad rows that failed validation
CREATE TABLE IF NOT EXISTS quarantine_log (
    city        TEXT,
    timestamp   TEXT,
    reason      TEXT,
    logged_at   TEXT DEFAULT (datetime('now'))
);

-- Monthly summary (will be populated by summarize.py)
CREATE TABLE IF NOT EXISTS monthly_summary (
    city        TEXT    NOT NULL,
    year_month  TEXT    NOT NULL,  -- format: '2024-01'
    avg_temp    REAL,
    min_temp    REAL,
    max_temp    REAL,
    avg_humidity REAL,
    total_precip REAL,
    PRIMARY KEY (city, year_month)
);