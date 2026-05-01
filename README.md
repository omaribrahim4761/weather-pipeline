# Weather Data Pipeline

A data engineering project that pulls hourly weather data for multiple cities,
validates it, stores it incrementally, and produces monthly summaries.

Built to demonstrate core data engineering concepts: ETL, incremental loading,
idempotency, data quality validation, and SQL aggregations.

---

## Pipeline Architecture
Scheduler (cron / manual)
│
▼

Ingestion        — fetch from Open-Meteo API (free, no key needed)
│
▼
Incremental load — watermark per city, only fetch new records
│
▼
Validation       — drop duplicates, flag nulls, range checks
│                       │
▼                       ▼
Storage          Quarantine log (bad rows)
(SQLite)
│
▼
Monthly summaries — avg/min/max temp, total precipitation

## Tech Stack

| Tool | Purpose |
|------|---------|
| Python 3.x | Core language |
| requests + tenacity | API calls with automatic retry |
| pandas | In-memory data transformation |
| SQLite | Local storage |
| pytest | Unit testing |

---

## Project Structure
weather_pipeline/
├── pipeline/
│   ├── ingest.py       # API fetching with retry logic
│   ├── validate.py     # data quality checks
│   ├── store.py        # DB writes, watermark management
│   ├── __init__.py
│   └── summarize.py    # monthly aggregations
├── db/
│   └── schema.sql      # table definitions
├── tests/
│   ├── __init__.py
│   └── test_validate.py
├── config.py           # cities list, settings
├── main.py             # pipeline orchestrator
└── requirements.txt

---

## Setup

```bash
# 1. Clone the repo
git clone https://github.com/omaribrahim4761/weather_pipeline.git
cd weather_pipeline

# 2. Create and activate virtual environment
python -m venv venv
venv\Scripts\activate      # Windows
source venv/bin/activate   # Mac/Linux

# 3. Install dependencies
pip install -r requirements.txt
```

---

## Run the pipeline

```bash
python main.py
```

On first run it fetches the last 30 days of data for all cities.
On every subsequent run it only fetches new records since the last run.

---

## Run the tests

```bash
pytest tests/ -v
```

---

## Cities tracked

Configured in `config.py` — defaults to Cairo, London, and New York.
Add any city by finding its latitude and longitude and appending to the `CITIES` list.

---

## Key concepts demonstrated

- **Incremental loading** — watermark stored in `pipeline_state` table prevents re-fetching old data
- **Idempotency** — re-running the pipeline never creates duplicates (`INSERT OR IGNORE`)
- **Data quality** — validation layer separates clean from bad rows before writing
- **Quarantine pattern** — bad rows are logged with reasons, not silently dropped
- **SQL aggregations** — monthly summaries computed with `GROUP BY` and upserted safely