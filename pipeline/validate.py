import pandas as pd
import logging

logging.basicConfig(level=logging.INFO, format="%(asctime)s — %(message)s")
logger = logging.getLogger(__name__)

REQUIRED_COLUMNS = ["city", "timestamp", "temp_c", "humidity", "wind_kph", "precip_mm"]


def validate(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """
    Validate a DataFrame of weather records.
    Returns (clean_df, bad_df) — bad rows include a 'reason' column.
    """
    bad_rows = []

    for idx, row in df.iterrows():
        reasons = []

        # Check for missing critical values
        if pd.isna(row["temp_c"]):
            reasons.append("missing temp_c")
        if pd.isna(row["humidity"]):
            reasons.append("missing humidity")

        # Sanity range checks
        if not pd.isna(row["temp_c"]) and not (-90 <= row["temp_c"] <= 60):
            reasons.append(f"temp_c out of range: {row['temp_c']}")
        if not pd.isna(row["humidity"]) and not (0 <= row["humidity"] <= 100):
            reasons.append(f"humidity out of range: {row['humidity']}")

        if reasons:
            bad_row = row.to_dict()
            bad_row["reason"] = "; ".join(reasons)
            bad_rows.append(idx)

    # Drop duplicates within the batch itself
    before = len(df)
    df = df.drop_duplicates(subset=["city", "timestamp"])
    dupes_dropped = before - len(df)

    if dupes_dropped:
        logger.info(f"Dropped {dupes_dropped} duplicate rows within batch")

    bad_df = df.loc[[i for i in bad_rows if i in df.index]].copy()
    if not bad_df.empty:
        bad_df["reason"] = "validation failed"

    clean_df = df.drop(index=[i for i in bad_rows if i in df.index])

    logger.info(f"Validation: {len(clean_df)} clean rows, {len(bad_df)} bad rows")
    return clean_df, bad_df