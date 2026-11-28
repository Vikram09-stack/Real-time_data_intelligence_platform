
import json
import logging
from datetime import datetime, timezone
from pathlib import Path

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry


# --------------------------------------------------
# 1. PROJECT CONFIGURATION
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parent.parent
LANDING_ZONE = PROJECT_ROOT / "landing_zone"
WEATHER_FOLDER = LANDING_ZONE / "weather"

USGS_URL = (
    "https://earthquake.usgs.gov/earthquakes/feed/v1.0/"
    "summary/all_day.geojson"
)

WEATHER_URL = "https://api.open-meteo.com/v1/forecast"

# Limit weather requests while testing
MAX_EVENTS = 10

LANDING_ZONE.mkdir(parents=True, exist_ok=True)
WEATHER_FOLDER.mkdir(parents=True, exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)


# --------------------------------------------------
# 2. CREATE A SESSION WITH AUTOMATIC RETRIES
# --------------------------------------------------

def create_session():
    session = requests.Session()

    retry_strategy = Retry(
        total=3,
        backoff_factor=1,
        status_forcelist=[429, 500, 502, 503, 504],
        allowed_methods=["GET"]
    )

    adapter = HTTPAdapter(max_retries=retry_strategy)

    session.mount("https://", adapter)

    return session


session = create_session()


# --------------------------------------------------
# 3. SAVE DATA AS JSON
# --------------------------------------------------

def save_json(data, file_path):
    with open(file_path, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4)

    logging.info("Saved file: %s", file_path)


# --------------------------------------------------
# 4. FETCH EARTHQUAKE DATA FROM USGS
# --------------------------------------------------

def fetch_earthquakes():

    logging.info("Fetching earthquake data from USGS...")

    response = session.get(USGS_URL, timeout=30)
    response.raise_for_status()

    earthquake_data = response.json()

    timestamp = datetime.now(timezone.utc).strftime(
        "%Y%m%d_%H%M%S"
    )

    file_path = LANDING_ZONE / f"earthquakes_{timestamp}.geojson"

    # Save the original GeoJSON response
    save_json(earthquake_data, file_path)

    logging.info(
        "Fetched %s earthquake events.",
        len(earthquake_data.get("features", []))
    )

    return earthquake_data


# --------------------------------------------------
# 5. FETCH WEATHER FOR AN EARTHQUAKE LOCATION
# --------------------------------------------------

def fetch_weather(event):

    properties = event.get("properties", {})
    coordinates = event.get("geometry", {}).get("coordinates")

    if not coordinates or len(coordinates) < 2:
        logging.warning("Skipping event without coordinates.")
        return

    longitude, latitude = coordinates[0], coordinates[1]

    event_id = event.get("id")

    params = {
        "latitude": latitude,
        "longitude": longitude,
        "current": (
            "temperature_2m,"
            "relative_humidity_2m,"
            "precipitation,"
            "weather_code,"
            "wind_speed_10m"
        ),
        "timezone": "UTC"
    }

    logging.info("Fetching weather for event %s...", event_id)

    try:
        response = session.get(
            WEATHER_URL,
            params=params,
            timeout=30
        )

        response.raise_for_status()

        weather_data = response.json()

        # Keep the original API response together with
        # the earthquake ID and coordinates.
        result = {
            "earthquake_id": event_id,
            "earthquake_place": properties.get("place"),
            "latitude": latitude,
            "longitude": longitude,
            "weather_response": weather_data
        }

        file_path = WEATHER_FOLDER / f"weather_{event_id}.json"

        save_json(result, file_path)

        return result

    except requests.RequestException as error:
        logging.error(
            "Weather request failed for %s: %s",
            event_id,
            error
        )
        return None


# --------------------------------------------------
# 6. MAIN INGESTION PIPELINE
# --------------------------------------------------

def main():

    logging.info("Starting data ingestion...")

    try:
        earthquake_data = fetch_earthquakes()

    except requests.RequestException as error:
        logging.error("Could not fetch USGS data: %s", error)
        return

    events = earthquake_data.get("features", [])

    # Process only the first 10 events for now
    events_to_process = events[:MAX_EVENTS]

    successful_weather_requests = 0

    for event in events_to_process:

        result = fetch_weather(event)

        if result is not None:
            successful_weather_requests += 1

    logging.info("Ingestion completed.")
    logging.info("Earthquakes received: %s", len(events))
    logging.info(
        "Weather requests successful: %s",
        successful_weather_requests
    )


if __name__ == "__main__":
    main()
