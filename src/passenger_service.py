"""Passenger-facing query & recommendation helpers for CrowdRipple.

Delegates occupancy, crowding, and delay calculations to Member 2 and Member 3
modules without duplicating their business logic.
"""
from __future__ import annotations

import pandas as pd

from src.crowd_delay import calculate_crowd_related_delays
from src.delay_analysis import calculate_delay
from src.demo_data import passenger_counts_to_records


def get_route_passenger_summary(
    datasets: dict[str, pd.DataFrame],
    route_id: str,
    initial_delay: float = 2.0,
    scheduled_dwell: float = 1.0,
    recovery_per_stop: float = 0.5,
) -> pd.DataFrame:
    """Return enriched stop-level crowding and delay info for a route."""
    pc = datasets["passenger_counts"]
    stops = datasets["stops"]
    events = datasets["bus_events"]

    route_pc = pc[pc["route_id"].astype(str) == str(route_id)].copy()
    if route_pc.empty:
        return pd.DataFrame()

    # Run Member 2 + Member 3 pipeline per bus on the route
    enriched_rows: list[dict] = []
    for bus_id, bus_group in route_pc.groupby("bus_id", sort=False):
        records = passenger_counts_to_records(bus_group)
        if not records:
            continue
        results = calculate_crowd_related_delays(
            data=records,
            initial_delay=initial_delay,
            scheduled_dwell=scheduled_dwell,
            recovery_per_stop=recovery_per_stop,
        )
        enriched_rows.extend(results)

    if not enriched_rows:
        return pd.DataFrame()

    result_df = pd.DataFrame(enriched_rows)

    # Attach stop names & coordinates if available
    if not stops.empty and "stop_id" in stops.columns:
        stop_cols = [c for c in ["stop_id", "name", "latitude", "longitude", "verification_status"] if c in stops.columns]
        result_df = result_df.merge(stops[stop_cols], on="stop_id", how="left")

    # Attach scheduled vs actual arrival delay from bus_events if available
    if not events.empty and {"bus_id", "stop_id", "scheduled_arrival", "actual_arrival"}.issubset(events.columns):
        route_events = events[events["route_id"].astype(str) == str(route_id)].copy()
        actual_delays = []
        for _, ev in route_events.iterrows():
            try:
                actual_delays.append(calculate_delay(str(ev["scheduled_arrival"]), str(ev["actual_arrival"])))
            except Exception:
                actual_delays.append(None)
        route_events["observed_delay_min"] = actual_delays
        ev_cols = ["bus_id", "stop_id", "scheduled_arrival", "actual_arrival", "observed_delay_min"]
        result_df = result_df.merge(route_events[ev_cols], on=["bus_id", "stop_id"], how="left")

    return result_df


def travel_advice(crowding_level: str, delay_minutes: float) -> str:
    """Return a concise, user-friendly travel tip for passengers."""
    if crowding_level in ("Over capacity", "Very high"):
        return "Very crowded — consider waiting for the next bus or boarding at an earlier stop."
    if crowding_level == "High" or delay_minutes >= 8:
        return "Busy service with noticeable delay — allow extra travel time."
    if crowding_level == "Moderate" or delay_minutes >= 4:
        return "Moderate crowding — standing room likely; minor delay expected."
    return "Comfortable travel conditions — seats likely available."
