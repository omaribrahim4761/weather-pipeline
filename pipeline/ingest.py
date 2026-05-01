from typing import Optional, Tuple
import requests
import pandas as pd
from datetime import datetime, timedelta
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type
import logging

logger = logging.getLogger(__name__)


@retry(
    retry=retry_if_exception_type(requests.exceptions.RequestException),
    stop=stop_after_attempt(3),
    wait=wait_exponential(multiplier=1, min=2, max=10),
    reraise=True
)
def fetch_weather(city: dict, start_date: str, end_date: str) -> pd.DataFrame:
    """
    Fetch hourly weather data for a city between two dates.
    Automatically retries up to 3 times on network errors,
    waiting 2s, then 4s, then 8s between attempts.
    """
    url = "https://archive-api.open-meteo.com/v1/archive"

    params = {
        "latitude":   city["lat"],
        "longitude":  city["lon"],
        "hourly":     "temperature_2m,relative_humidity_2m,windspeed_10m,precipitation",
        "start_date": start_date,
        "end_date":   end_date,
        "timezone":   "UTC",
    }

    response = requests.get(url, params=params, timeout=10)
    response.raise_for_status()
    data = response.json()

    hourly = data["hourly"]
    df = pd.DataFrame({
        "timestamp":  hourly["time"],
        "temp_c":     hourly["temperature_2m"],
        "humidity":   hourly["relative_humidity_2m"],
        "wind_kph":   hourly["windspeed_10m"],
        "precip_mm":  hourly["precipitation"],
    })

    df["city"] = city["name"]
    df["timestamp"] = pd.to_datetime(df["timestamp"])
    return df


def get_date_range(watermark: Optional[str], initial_days: int) -> Tuple[str, str]:
    """
    If we have a watermark, fetch from the day after.
    If first run, fetch the last `initial_days` days.
    """
    today = datetime.utcnow().date()
    end_date = str(today - timedelta(days=1))

    if watermark:
        last = datetime.fromisoformat(watermark).date()
        start_date = str(last + timedelta(days=1))
    else:
        start_date = str(today - timedelta(days=initial_days))

    return start_date, end_date