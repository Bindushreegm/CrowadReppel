"""Shared dataset loader and Ballari City simulated demo data for CrowdRipple.

Supports all five CrowdRipple CSV tables:
- stops.csv
- routes.csv
- route_stops.csv
- passenger_counts.csv
- bus_events.csv

Follows CrowdRipple Data Accuracy & Limitations guidelines:
- Distinguishes verified, mapped_unverified, and simulated data.
- Scopes default demo data strictly to Ballari City, Karnataka, India.
"""
from __future__ import annotations

from pathlib import Path
import pandas as pd

from src.data_loader import EXPECTED_COLUMNS

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"

ALL_EXPECTED_COLUMNS: dict[str, list[str]] = {
    **EXPECTED_COLUMNS,
    "route_stops": ["route_id", "stop_id", "stop_sequence"],
}

# Approximate geographic bounding box for Ballari City, Karnataka, India
BALLARI_LAT_RANGE = (15.05, 15.25)
BALLARI_LON_RANGE = (76.80, 77.05)


def classify_dataset_source(datasets: dict[str, pd.DataFrame]) -> str:
    """Clearly label dataset status based on passenger_counts data_status values."""
    pc = datasets.get("passenger_counts", pd.DataFrame())
    if pc.empty:
        return "No passenger observations available"
    if "data_status" in pc.columns:
        statuses = pc["data_status"].dropna().astype(str).str.lower()
        if not statuses.empty and statuses.eq("simulated").all():
            return "Simulated demonstration dataset (Ballari City)"
        if not statuses.empty and statuses.eq("verified").all():
            return "Verified Ballari City dataset"
        return "Mixed dataset — check individual data_status values"
    return "Passenger dataset — verification status unavailable"


def get_simulated_datasets() -> dict[str, pd.DataFrame]:
    """Return a consistent, clearly labeled Ballari City simulated dataset."""
    stops = pd.DataFrame([
        {
            "stop_id": "BLY_S1",
            "name": "Ballari Central Bus Stand",
            "latitude": 15.1394,
            "longitude": 76.9214,
            "osm_type": "node",
            "osm_id": "sim_1001",
            "source": "Simulated Demo (Ballari)",
            "verification_status": "simulated",
        },
        {
            "stop_id": "BLY_S2",
            "name": "Royal Circle",
            "latitude": 15.1428,
            "longitude": 76.9265,
            "osm_type": "node",
            "osm_id": "sim_1002",
            "source": "Simulated Demo (Ballari)",
            "verification_status": "simulated",
        },
        {
            "stop_id": "BLY_S3",
            "name": "Gandhi Nagar Cross",
            "latitude": 15.1482,
            "longitude": 76.9321,
            "osm_type": "node",
            "osm_id": "sim_1003",
            "source": "Simulated Demo (Ballari)",
            "verification_status": "simulated",
        },
        {
            "stop_id": "BLY_S4",
            "name": "VIMS Hospital Gate",
            "latitude": 15.1536,
            "longitude": 76.9390,
            "osm_type": "node",
            "osm_id": "sim_1004",
            "source": "Simulated Demo (Ballari)",
            "verification_status": "simulated",
        },
        {
            "stop_id": "BLY_S5",
            "name": "Cantonment Railway Junction",
            "latitude": 15.1460,
            "longitude": 76.9120,
            "osm_type": "node",
            "osm_id": "sim_1005",
            "source": "Simulated Demo (Ballari)",
            "verification_status": "simulated",
        },
        {
            "stop_id": "BLY_S6",
            "name": "Infantry Road Circle",
            "latitude": 15.1510,
            "longitude": 76.9185,
            "osm_type": "node",
            "osm_id": "sim_1006",
            "source": "Simulated Demo (Ballari)",
            "verification_status": "simulated",
        },
        {
            "stop_id": "BLY_S7",
            "name": "Patel Nagar Main Road",
            "latitude": 15.1562,
            "longitude": 76.9275,
            "osm_type": "node",
            "osm_id": "sim_1007",
            "source": "Simulated Demo (Ballari)",
            "verification_status": "simulated",
        },
        {
            "stop_id": "BLY_S8",
            "name": "Cowl Bazaar Circle",
            "latitude": 15.1342,
            "longitude": 76.9158,
            "osm_type": "node",
            "osm_id": "sim_1008",
            "source": "Simulated Demo (Ballari)",
            "verification_status": "simulated",
        },
    ])

    routes = pd.DataFrame([
        {
            "route_id": "R101",
            "route_name": "Central Bus Stand - VIMS Hospital",
            "start_stop": "BLY_S1",
            "end_stop": "BLY_S4",
            "operator": "KKRTC (Simulated)",
            "verification_status": "simulated",
            "source": "Simulated Demo (Ballari)",
        },
        {
            "route_id": "R202",
            "route_name": "Central Bus Stand - Cantonment - Patel Nagar",
            "start_stop": "BLY_S1",
            "end_stop": "BLY_S7",
            "operator": "KKRTC (Simulated)",
            "verification_status": "simulated",
            "source": "Simulated Demo (Ballari)",
        },
        {
            "route_id": "R303",
            "route_name": "Cowl Bazaar - Royal Circle - VIMS Corridor",
            "start_stop": "BLY_S8",
            "end_stop": "BLY_S4",
            "operator": "KKRTC (Simulated)",
            "verification_status": "simulated",
            "source": "Simulated Demo (Ballari)",
        },
    ])

    route_stops = pd.DataFrame([
        {"route_id": "R101", "stop_id": "BLY_S1", "stop_sequence": 1},
        {"route_id": "R101", "stop_id": "BLY_S2", "stop_sequence": 2},
        {"route_id": "R101", "stop_id": "BLY_S3", "stop_sequence": 3},
        {"route_id": "R101", "stop_id": "BLY_S4", "stop_sequence": 4},
        {"route_id": "R202", "stop_id": "BLY_S1", "stop_sequence": 1},
        {"route_id": "R202", "stop_id": "BLY_S5", "stop_sequence": 2},
        {"route_id": "R202", "stop_id": "BLY_S6", "stop_sequence": 3},
        {"route_id": "R202", "stop_id": "BLY_S7", "stop_sequence": 4},
        {"route_id": "R303", "stop_id": "BLY_S8", "stop_sequence": 1},
        {"route_id": "R303", "stop_id": "BLY_S2", "stop_sequence": 2},
        {"route_id": "R303", "stop_id": "BLY_S4", "stop_sequence": 3},
    ])

    passenger_counts = pd.DataFrame([
        # Route R101, Bus B101
        {"bus_id": "B101", "route_id": "R101", "stop_id": "BLY_S1", "observation_time": "08:00", "boarding": 24, "alighting": 0, "occupancy": 24, "capacity": 40, "data_status": "simulated"},
        {"bus_id": "B101", "route_id": "R101", "stop_id": "BLY_S2", "observation_time": "08:12", "boarding": 16, "alighting": 4, "occupancy": 36, "capacity": 40, "data_status": "simulated"},
        {"bus_id": "B101", "route_id": "R101", "stop_id": "BLY_S3", "observation_time": "08:25", "boarding": 10, "alighting": 6, "occupancy": 40, "capacity": 40, "data_status": "simulated"},
        {"bus_id": "B101", "route_id": "R101", "stop_id": "BLY_S4", "observation_time": "08:38", "boarding": 4, "alighting": 22, "occupancy": 22, "capacity": 40, "data_status": "simulated"},
        # Route R101, Bus B102
        {"bus_id": "B102", "route_id": "R101", "stop_id": "BLY_S1", "observation_time": "08:30", "boarding": 18, "alighting": 0, "occupancy": 18, "capacity": 40, "data_status": "simulated"},
        {"bus_id": "B102", "route_id": "R101", "stop_id": "BLY_S2", "observation_time": "08:42", "boarding": 15, "alighting": 3, "occupancy": 30, "capacity": 40, "data_status": "simulated"},
        {"bus_id": "B102", "route_id": "R101", "stop_id": "BLY_S3", "observation_time": "08:55", "boarding": 12, "alighting": 5, "occupancy": 37, "capacity": 40, "data_status": "simulated"},
        {"bus_id": "B102", "route_id": "R101", "stop_id": "BLY_S4", "observation_time": "09:08", "boarding": 3, "alighting": 18, "occupancy": 22, "capacity": 40, "data_status": "simulated"},
        # Route R202, Bus B201
        {"bus_id": "B201", "route_id": "R202", "stop_id": "BLY_S1", "observation_time": "08:15", "boarding": 14, "alighting": 0, "occupancy": 14, "capacity": 40, "data_status": "simulated"},
        {"bus_id": "B201", "route_id": "R202", "stop_id": "BLY_S5", "observation_time": "08:28", "boarding": 12, "alighting": 4, "occupancy": 22, "capacity": 40, "data_status": "simulated"},
        {"bus_id": "B201", "route_id": "R202", "stop_id": "BLY_S6", "observation_time": "08:40", "boarding": 9, "alighting": 5, "occupancy": 26, "capacity": 40, "data_status": "simulated"},
        {"bus_id": "B201", "route_id": "R202", "stop_id": "BLY_S7", "observation_time": "08:52", "boarding": 4, "alighting": 12, "occupancy": 18, "capacity": 40, "data_status": "simulated"},
        # Route R303, Bus B301
        {"bus_id": "B301", "route_id": "R303", "stop_id": "BLY_S8", "observation_time": "08:20", "boarding": 20, "alighting": 0, "occupancy": 20, "capacity": 40, "data_status": "simulated"},
        {"bus_id": "B301", "route_id": "R303", "stop_id": "BLY_S2", "observation_time": "08:34", "boarding": 18, "alighting": 4, "occupancy": 34, "capacity": 40, "data_status": "simulated"},
        {"bus_id": "B301", "route_id": "R303", "stop_id": "BLY_S4", "observation_time": "08:49", "boarding": 5, "alighting": 20, "occupancy": 19, "capacity": 40, "data_status": "simulated"},
    ])

    bus_events = pd.DataFrame([
        {"bus_id": "B101", "route_id": "R101", "stop_id": "BLY_S1", "scheduled_arrival": "08:00", "actual_arrival": "08:02", "scheduled_departure": "08:01", "actual_departure": "08:04", "data_status": "simulated"},
        {"bus_id": "B101", "route_id": "R101", "stop_id": "BLY_S2", "scheduled_arrival": "08:12", "actual_arrival": "08:16", "scheduled_departure": "08:13", "actual_departure": "08:18", "data_status": "simulated"},
        {"bus_id": "B101", "route_id": "R101", "stop_id": "BLY_S3", "scheduled_arrival": "08:25", "actual_arrival": "08:32", "scheduled_departure": "08:26", "actual_departure": "08:34", "data_status": "simulated"},
        {"bus_id": "B101", "route_id": "R101", "stop_id": "BLY_S4", "scheduled_arrival": "08:38", "actual_arrival": "08:46", "scheduled_departure": "08:39", "actual_departure": "08:48", "data_status": "simulated"},
        {"bus_id": "B102", "route_id": "R101", "stop_id": "BLY_S1", "scheduled_arrival": "08:30", "actual_arrival": "08:31", "scheduled_departure": "08:31", "actual_departure": "08:32", "data_status": "simulated"},
        {"bus_id": "B102", "route_id": "R101", "stop_id": "BLY_S2", "scheduled_arrival": "08:42", "actual_arrival": "08:45", "scheduled_departure": "08:43", "actual_departure": "08:47", "data_status": "simulated"},
        {"bus_id": "B102", "route_id": "R101", "stop_id": "BLY_S3", "scheduled_arrival": "08:55", "actual_arrival": "09:00", "scheduled_departure": "08:56", "actual_departure": "09:02", "data_status": "simulated"},
        {"bus_id": "B102", "route_id": "R101", "stop_id": "BLY_S4", "scheduled_arrival": "09:08", "actual_arrival": "09:14", "scheduled_departure": "09:09", "actual_departure": "09:16", "data_status": "simulated"},
        {"bus_id": "B201", "route_id": "R202", "stop_id": "BLY_S1", "scheduled_arrival": "08:15", "actual_arrival": "08:15", "scheduled_departure": "08:16", "actual_departure": "08:16", "data_status": "simulated"},
        {"bus_id": "B201", "route_id": "R202", "stop_id": "BLY_S5", "scheduled_arrival": "08:28", "actual_arrival": "08:30", "scheduled_departure": "08:29", "actual_departure": "08:31", "data_status": "simulated"},
        {"bus_id": "B201", "route_id": "R202", "stop_id": "BLY_S6", "scheduled_arrival": "08:40", "actual_arrival": "08:42", "scheduled_departure": "08:41", "actual_departure": "08:43", "data_status": "simulated"},
        {"bus_id": "B201", "route_id": "R202", "stop_id": "BLY_S7", "scheduled_arrival": "08:52", "actual_arrival": "08:53", "scheduled_departure": "08:53", "actual_departure": "08:54", "data_status": "simulated"},
        {"bus_id": "B301", "route_id": "R303", "stop_id": "BLY_S8", "scheduled_arrival": "08:20", "actual_arrival": "08:21", "scheduled_departure": "08:21", "actual_departure": "08:22", "data_status": "simulated"},
        {"bus_id": "B301", "route_id": "R303", "stop_id": "BLY_S2", "scheduled_arrival": "08:34", "actual_arrival": "08:39", "scheduled_departure": "08:35", "actual_departure": "08:41", "data_status": "simulated"},
        {"bus_id": "B301", "route_id": "R303", "stop_id": "BLY_S4", "scheduled_arrival": "08:49", "actual_arrival": "08:55", "scheduled_departure": "08:50", "actual_departure": "08:57", "data_status": "simulated"},
    ])

    return {
        "stops": stops,
        "routes": routes,
        "route_stops": route_stops,
        "passenger_counts": passenger_counts,
        "bus_events": bus_events,
    }


def load_local_csv_datasets(data_dir: Path = DATA_DIR) -> tuple[dict[str, pd.DataFrame], str]:
    """Load all five CSV files directly from data/ (matching Bindushree's schema)."""
    files = {
        "stops": "stops.csv",
        "routes": "routes.csv",
        "route_stops": "route_stops.csv",
        "passenger_counts": "passenger_counts.csv",
        "bus_events": "bus_events.csv",
    }
    datasets: dict[str, pd.DataFrame] = {}
    for key, filename in files.items():
        path = Path(data_dir) / filename
        datasets[key] = pd.read_csv(path) if path.exists() else pd.DataFrame(columns=ALL_EXPECTED_COLUMNS[key])
    return datasets, classify_dataset_source(datasets)


def load_initial_datasets() -> tuple[dict[str, pd.DataFrame], str]:
    """Load CSVs from data/ if populated; otherwise load clearly labeled Ballari demo data."""
    try:
        loaded, label = load_local_csv_datasets()
        if not loaded["passenger_counts"].empty and not loaded["stops"].empty:
            return loaded, label
    except Exception:
        pass
    demo = get_simulated_datasets()
    return demo, classify_dataset_source(demo)


def check_ballari_bounds(stops_df: pd.DataFrame) -> list[str]:
    """Warn if any stop coordinates fall outside Ballari City bounds."""
    warnings: list[str] = []
    if stops_df.empty or not {"latitude", "longitude"}.issubset(stops_df.columns):
        return warnings
    lat = pd.to_numeric(stops_df["latitude"], errors="coerce")
    lon = pd.to_numeric(stops_df["longitude"], errors="coerce")
    outside = (
        lat.notna()
        & lon.notna()
        & (~lat.between(*BALLARI_LAT_RANGE) | ~lon.between(*BALLARI_LON_RANGE))
    )
    if outside.any():
        warnings.append(
            f"stops: {int(outside.sum())} stop(s) fall outside Ballari City bounds "
            f"(lat {BALLARI_LAT_RANGE[0]}–{BALLARI_LAT_RANGE[1]}, lon {BALLARI_LON_RANGE[0]}–{BALLARI_LON_RANGE[1]})."
        )
    return warnings


def passenger_counts_to_records(pc_df: pd.DataFrame) -> list[dict]:
    """Convert passenger_counts DataFrame rows into records for Member 2/3 functions."""
    records: list[dict] = []
    if pc_df.empty:
        return records

    for _, row in pc_df.iterrows():
        try:
            boarding = int(row["boarding"])
            alighting = int(row["alighting"])
            occupancy = int(row["occupancy"])
            capacity = int(row["capacity"])
        except (ValueError, TypeError, KeyError):
            continue

        previous_occupancy = max(0, occupancy - boarding + alighting)
        records.append({
            "bus_id": str(row.get("bus_id", "UNKNOWN")),
            "route_id": str(row.get("route_id", "UNKNOWN")),
            "stop_id": str(row.get("stop_id", "UNKNOWN")),
            "observation_time": str(row.get("observation_time", "")),
            "previous_occupancy": previous_occupancy,
            "boarding": boarding,
            "alighting": alighting,
            "capacity": capacity,
            "data_status": str(row.get("data_status", "unknown")),
        })

    return records


def check_uploaded_columns(name: str, df: pd.DataFrame) -> list[str]:
    """Return list of missing required columns for a named dataset."""
    expected = ALL_EXPECTED_COLUMNS.get(name, [])
    return [col for col in expected if col not in df.columns]
