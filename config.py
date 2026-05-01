# The cities we'll pull weather data for
# Coordinates come from Open-Meteo's free API (no key needed)
CITIES = [
    {"name": "Cairo",    "lat": 30.06,  "lon": 31.25},
    {"name": "London",   "lat": 51.51,  "lon": -0.13},
    {"name": "New York", "lat": 40.71,  "lon": -74.01},
]

# How many past days to fetch on the very first run
INITIAL_DAYS = 30

# Where the database file will be saved
DB_PATH = "db/weather.db"