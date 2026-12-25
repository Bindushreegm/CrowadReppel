"""Shared dataset loader and simulated demo data for CrowdRipple.

Provides a clearly labeled simulated dataset (Ballari transport demo) when the
CSV templates in data/ are empty, and integrates Member 1's loader & validator.
"""
from __future__ import annotations

import pandas as pd

from src.data_loader import EXPECTED_COLUMNS, load_all_data


def get_simulated_datasets() -> dict[str, pd.DataFrame]:
    """Return a consistent, clearly labeled simulated dataset for demo mode."""
    stops = pd.DataFrame([
        {
            "stop_id": "S1",
            "name": "Ballari Central Bus Stand",
            "latitude": 15.1394,
            "longitude": 76.9214,
            "osm_type": "node",
            "osm_id": "sim_1001",
            "source": "Simulated Demo",
            "verification_status": "simulated",
        },
        {
            "stop_id": "S2",
            "name": "Royal Circle",
            "latitude": 15.1428,
            "longitude": 76.9265,
            "osm_type": "node",
            "osm_id": "sim_1002",
            "source": "Simulated Demo",
            "verification_status": "simulated",
        },
        {
            "stop_id": "S3",
            "name": "Gandhi Nagar Cross",
            "latitude": 15.1482,
            "longitude": 76.9321,
            "osm_type": "node",
            "osm_id": "sim_1003",
            "source": "Simulated Demo",
            "verification_status": "simulated",
        },
        {
            "stop_id": "S4",
            "name": "VIMS Hospital Gate",
            "latitude": 15.1536,
            "longitude": 76.9390,
            "osm_type": "node",
            "osm_id": "sim_1004",
            "source": "Simulated Demo",
            "verification_status": "simulated",
        },
        {
            "stop_id": "S5",
            "name": "Cantonment Railway Junction",
            "latitude": 15.1460,
            "longitude": 76.9120,
            "osm_type": "node",
            "osm_id": "sim_1005",
            "source": "Simulated Demo",
            "verification_status": "simulated",
        },
        {
            "stop_id": "S6",
            "name": "Infantry Road Circle",
            "latitude": 15.1510,
            "longitude": 76.9185,
            "osm_type": "node",
            "osm_id": "sim_1006",
            "source": "Simulated Demo",
            "verification_status": "simulated",
        },
    ])

    routes = pd.DataFrame([
        {
            "route_id": "R101",
            "route_name": "Central Bus Stand - VIMS Hospital",
            "start_stop": "S1",
            "end_stop": "S4",
            "operator": "KKRTC (Simulated)",
            "verification_status": "simulated",
            "source": "Simulated Demo",
        },
        {
            "route_id": "R202",
            "route_name": "Central Bus Stand - Cantonment Loop",
            "start_stop": "S1",
            "end_stop": "S6",
            "operator": "KKRTC (Simulated)",
            "verification_status": "simulated",
            "source": "Simulated Demo",
        },
    ])

    passenger_counts = pd.DataFrame([
        # Route R101, Bus B101
        {"bus_id": "B101", "route_id": "R101", "stop_id": "S1", "observation_time": "08:00", "boarding": 24, "alighting": 0, "occupancy": 24, "capacity": 40, "data_status": "simulated"},
        {"bus_id": "B101", "route_id": "R101", "stop_id": "S2", "observation_time": "08:12", "boarding": 16, "alighting": 4, "occupancy": 36, "capacity": 40, "data_status": "simulated"},
        {"bus_id": "B101", "route_id": "R101", "stop_id": "S3", "observation_time": "08:25", "boarding": 10, "alighting": 6, "occupancy": 40, "capacity": 40, "data_status": "simulated"},
        {"bus_id": "B101", "route_id": "R101", "stop_id": "S4", "observation_time": "08:38", "boarding": 4, "alighting": 22, "occupancy": 22, "capacity": 40, "data_status": "simulated"},
        # Route R101, Bus B102
        {"bus_id": "B102", "route_id": "R101", "stop_id": "S1", "observation_time": "08:30", "boarding": 18, "alighting": 0, "occupancy": 18, "capacity": 40, "data_status": "simulated"},
        {"bus_id": "B102", "route_id": "R101", "stop_id": "S2", "observation_time": "08:42", "boarding": 15, "alighting": 3, "occupancy": 30, "capacity": 40, "data_status": "simulated"},
        {"bus_id": "B102", "route_id": "R101", "stop_id": "S3", "observation_time": "08:55", "boarding": 12, "alighting": 5, "occupancy": 37, "capacity": 40, "data_status": "simulated"},
        {"bus_id": "B102", "route_id": "R101", "stop_id": "S4", "observation_time": "09:08", "boarding": 3, "alighting": 18, "occupancy": 22, "capacity": 40, "data_status": "simulated"},
        # Route R202, Bus B201
        {"bus_id": "B201", "route_id": "R202", "stop_id": "S1", "observation_time": "08:15", "boarding": 14, "alighting": 0, "occupancy": 14, "capacity": 40, "data_status": "simulated"},
        {"bus_id": "B201", "route_id": "R202", "stop_id": "S5", "observation_time": "08:28", "boarding": 12, "alighting": 4, "occupancy": 22, "capacity": 40, "data_status": "simulated"},
        {"bus_id": "B201", "route_id": "R202", "stop_id": "S6", "observation_time": "08:40", "boarding": 6, "alighting": 10, "occupancy": 18, "capacity": 40, "data_status": "simulated"},
    ])

    bus_events = pd.DataFrame([
        {"bus_id": "B101", "route_id": "R101", "stop_id": "S1", "scheduled_arrival": "08:00", "actual_arrival": "08:02", "scheduled_departure": "08:01", "actual_departure": "08:04", "data_status": "simulated"},
        {"bus_id": "B101", "route_id": "R101", "stop_id": "S2", "scheduled_arrival": "08:12", "actual_arrival": "08:16", "scheduled_departure": "08:13", "actual_departure": "08:18", "data_status": "simulated"},
        {"bus_id": "B101", "route_id": "R101", "stop_id": "S3", "scheduled_arrival": "08:25", "actual_arrival": "08:32", "scheduled_departure": "08:26", "actual_departure": "08:34", "data_status": "simulated"},
        {"bus_id": "B101", "route_id": "R101", "stop_id": "S4", "scheduled_arrival": "08:38", "actual_arrival": "08:46", "scheduled_departure": "08:39", "actual_departure": "08:48", "data_status": "simulated"},
        {"bus_id": "B102", "route_id": "R101", "stop_id": "S1", "scheduled_arrival": "08:30", "actual_arrival": "08:31", "scheduled_departure": "08:31", "actual_departure": "08:32", "data_status": "simulated"},
        {"bus_id": "B102", "route_id": "R101", "stop_id": "S2", "scheduled_arrival": "08:42", "actual_arrival": "08:45", "scheduled_departure": "08:43", "actual_departure": "08:47", "data_status": "simulated"},
        {"bus_id": "B102", "route_id": "R101", "stop_id": "S3", "scheduled_arrival": "08:55", "actual_arrival": "09:00", "scheduled_departure": "08:56", "actual_departure": "09:02", "data_status": "simulated"},
        {"bus_id": "B102", "route_id": "R101", "stop_id": "S4", "scheduled_arrival": "09:08", "actual_arrival": "09:14", "scheduled_departure": "09:09", "actual_departure": "09:16", "data_status": "simulated"},
        {"bus_id": "B201", "route_id": "R202", "stop_id": "S1", "scheduled_arrival": "08:15", "actual_arrival": "08:15", "scheduled_departure": "08:16", "actual_departure": "08:16", "data_status": "simulated"},
        {"bus_id": "B201", "route_id": "R202", "stop_id": "S5", "scheduled_arrival": "08:28", "actual_arrival": "08:30", "scheduled_departure": "08:29", "actual_departure": "08:31", "data_status": "simulated"},
        {"bus_id": "B201", "route_id": "R202", "stop_id": "S6", "scheduled_arrival": "08:40", "actual_arrival": "08:41", "scheduled_departure": "08:41", "actual_departure": "08:42", "data_status": "simulated"},
    ])

    return {
        "stops": stops,
        "routes": routes,
        "passenger_counts": passenger_counts,
        "bus_events": bus_events,
    }


def load_initial_datasets() -> tuple[dict[str, pd.DataFrame], str]:
    """Load CSVs from data/ if populated; otherwise return simulated demo data."""
    try:
        loaded = load_all_data()
        if all(not df.empty for df in loaded.values()):
            return loaded, "Loaded from data/ directory"
    except Exception:
        pass
    return get_simulated_datasets(), "Simulated demonstration dataset (data/ CSV templates are empty)"


def passenger_counts_to_records(pc_df: pd.DataFrame) -> list[dict]:
    """Convert passenger_counts DataFrame rows into records for Member 2/3 functions.

    Computes each stop's `previous_occupancy` from occupancy, boarding, and alighting
    so Member 2's `calculate_occupancy` and `identify_crowded_buses` work directly
    without duplicating their calculations.
    """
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
    expected = EXPECTED_COLUMNS.get(name, [])
    return [col for col in expected if col not in df.columns]
