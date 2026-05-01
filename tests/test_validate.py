import pandas as pd
import pytest
from pipeline.validate import validate


def make_row(city="Cairo", timestamp="2024-01-01 00:00:00",
             temp_c=25.0, humidity=60.0, wind_kph=10.0, precip_mm=0.0):
    """Helper to create a single weather row as a DataFrame."""
    return pd.DataFrame([{
        "city": city, "timestamp": timestamp,
        "temp_c": temp_c, "humidity": humidity,
        "wind_kph": wind_kph, "precip_mm": precip_mm
    }])


# ── Clean data ──────────────────────────────────────────────────────────────

def test_valid_row_passes():
    """A perfectly normal row should come out clean."""
    df = make_row()
    clean, bad = validate(df)
    assert len(clean) == 1
    assert len(bad) == 0


# ── Missing values ───────────────────────────────────────────────────────────

def test_missing_temp_flagged():
    """A row with no temperature should be quarantined."""
    df = make_row(temp_c=None)
    clean, bad = validate(df)
    assert len(clean) == 0
    assert len(bad) == 1


def test_missing_humidity_flagged():
    """A row with no humidity should be quarantined."""
    df = make_row(humidity=None)
    clean, bad = validate(df)
    assert len(clean) == 0
    assert len(bad) == 1


# ── Out-of-range values ──────────────────────────────────────────────────────

def test_temp_too_high_flagged():
    """Temperature above 60°C is physically impossible — should be flagged."""
    df = make_row(temp_c=999.0)
    clean, bad = validate(df)
    assert len(clean) == 0
    assert len(bad) == 1


def test_temp_too_low_flagged():
    """Temperature below -90°C should be flagged."""
    df = make_row(temp_c=-100.0)
    clean, bad = validate(df)
    assert len(clean) == 0
    assert len(bad) == 1


def test_humidity_out_of_range_flagged():
    """Humidity must be between 0 and 100."""
    df = make_row(humidity=150.0)
    clean, bad = validate(df)
    assert len(clean) == 0
    assert len(bad) == 1


# ── Duplicates ───────────────────────────────────────────────────────────────

def test_duplicate_rows_deduplicated():
    """Two identical rows should be collapsed into one."""
    row = make_row()
    df = pd.concat([row, row], ignore_index=True)
    clean, bad = validate(df)
    assert len(clean) == 1


def test_mixed_batch():
    """A batch with one good and one bad row should split correctly."""
    good = make_row(city="London", timestamp="2024-01-01 01:00:00")
    bad  = make_row(city="Cairo",  timestamp="2024-01-01 00:00:00", temp_c=None)
    df = pd.concat([good, bad], ignore_index=True)
    clean, bad_df = validate(df)
    assert len(clean) == 1
    assert len(bad_df) == 1