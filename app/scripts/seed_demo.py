"""
Fill the cache with demo data, so the API and UI work without an AEMET token.

The values come from the December 2020 test fixture. Gaps are filled and each
station gets a small temperature offset. This is not real data for every station,
so each record is named "DEMO <station id>".
"""

import json
from pathlib import Path

import pandas as pd
from sqlalchemy import text

from app.db.connection import SessionLocal
from app.enums.enums import Station
from app.utils.api_utils import cache_weather_data

FIXTURE = Path("tests/mock_data/valid_mock_data.json")
GRID = pd.date_range("2020-11-30", "2021-01-01", freq="10min", tz="UTC")


def build_records(station_id: str, offset: float) -> list[dict]:
    """Build one record per 10-minute step for a station."""
    df = pd.DataFrame(json.loads(FIXTURE.read_text())).replace("NaN", None)
    df["fhora"] = pd.to_datetime(df["fhora"], utc=True)
    df = df.dropna(subset=["temp", "pres", "vel"]).drop_duplicates("fhora")
    df = df.set_index("fhora").sort_index().reindex(GRID, method="nearest")
    df["temp"] = (df["temp"].astype(float) + offset).round(1)
    df["identificacion"] = station_id
    df["nombre"] = f"DEMO {station_id}"
    df["fhora"] = [ts.isoformat() for ts in df.index]
    # to_json turns missing values into null, which the API already handles
    return json.loads(df.to_json(orient="records"))


def main() -> None:
    """Replace any previous demo data with a fresh copy."""
    with SessionLocal() as db:
        db.execute(text("DELETE FROM weather_data WHERE data LIKE '%\"DEMO %'"))
        db.commit()
        for index, station in enumerate(Station):
            cache_weather_data(db, build_records(station.value, index * 1.5))


if __name__ == "__main__":
    main()
