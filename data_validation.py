"""Data-quality checks for CrowdRipple CSV datasets."""
from __future__ import annotations
import pandas as pd
from src.data_loader import load_and_check_columns

def validate_data(datasets: dict[str, pd.DataFrame]) -> dict[str, list[str]]:
    """
    Validate loaded datasets. Returns a dictionary of issue lists.
    Empty issue lists mean no detected problems for that check.
    """
    issues: dict[str, list[str]] = {
        "missing_values": [],
        "duplicates": [],
        "invalid_passenger_counts": [],
        "invalid_times": [],
        "missing_references": [],
        "invalid_coordinates": [],
    }

    required = {
        "stops": ["stop_id", "latitude", "longitude"],
        "routes": ["route_id", "start_stop", "end_stop"],
        "passenger_counts": ["bus_id", "route_id", "stop_id", "observation_time",
                             "boarding", "alighting", "occupancy", "capacity"],
        "bus_events": ["bus_id", "route_id", "stop_id", "scheduled_arrival",
                       "actual_arrival", "scheduled_departure", "actual_departure"],
    }

    # Missing values
    for name, columns in required.items():
        df = datasets[name]
        for column in columns:
            if column in df.columns:
                count = int(df[column].isna().sum())
                if count:
                    issues["missing_values"].append(f"{name}.{column}: {count} missing value(s)")

    # Duplicate identifiers / records
    for name, key in [("stops", "stop_id"), ("routes", "route_id")]:
        df = datasets[name]
        if key in df.columns:
            dupes = int(df[key].dropna().duplicated().sum())
            if dupes:
                issues["duplicates"].append(f"{name}.{key}: {dupes} duplicate value(s)")

    for name, keys in [
        ("passenger_counts", ["bus_id", "route_id", "stop_id", "observation_time"]),
        ("bus_events", ["bus_id", "route_id", "stop_id", "scheduled_arrival"]),
    ]:
        df = datasets[name]
        if all(k in df.columns for k in keys):
            dupes = int(df.duplicated(subset=keys).sum())
            if dupes:
                issues["duplicates"].append(f"{name}: {dupes} duplicate record(s) for {keys}")

    # Coordinates
    stops = datasets["stops"]
    if {"latitude", "longitude"}.issubset(stops.columns):
        lat = pd.to_numeric(stops["latitude"], errors="coerce")
        lon = pd.to_numeric(stops["longitude"], errors="coerce")
        bad = lat.isna() | lon.isna() | ~lat.between(-90, 90) | ~lon.between(-180, 180)
        if bad.any():
            issues["invalid_coordinates"].append(f"stops: {int(bad.sum())} invalid coordinate row(s)")

    # Passenger counts must be numeric and non-negative; occupancy cannot exceed capacity.
    pc = datasets["passenger_counts"]
    count_cols = ["boarding", "alighting", "occupancy", "capacity"]
    if all(c in pc.columns for c in count_cols):
        nums = pc[count_cols].apply(pd.to_numeric, errors="coerce")
        bad_numeric = nums.isna().any(axis=1)
        bad_negative = (nums < 0).any(axis=1)
        bad_capacity = nums["capacity"] <= 0
        over_capacity = nums["occupancy"] > nums["capacity"]
        bad = bad_numeric | bad_negative | bad_capacity | over_capacity
        if bad.any():
            issues["invalid_passenger_counts"].append(
                f"passenger_counts: {int(bad.sum())} row(s) have non-numeric/negative counts, "
                "non-positive capacity, or occupancy above capacity"
            )

    # Parse times and check event chronology. Different timezone formats are accepted by pandas.
    for name, columns in [
        ("passenger_counts", ["observation_time"]),
        ("bus_events", ["scheduled_arrival", "actual_arrival",
                        "scheduled_departure", "actual_departure"]),
    ]:
        df = datasets[name]
        parsed = {}
        for col in columns:
            if col in df.columns:
                parsed[col] = pd.to_datetime(df[col], errors="coerce")
                bad = df[col].notna() & parsed[col].isna()
                if bad.any():
                    issues["invalid_times"].append(f"{name}.{col}: {int(bad.sum())} invalid time value(s)")

        if name == "bus_events" and all(c in parsed for c in columns):
            bad_scheduled = (
                parsed["scheduled_arrival"].notna()
                & parsed["scheduled_departure"].notna()
                & (parsed["scheduled_departure"] < parsed["scheduled_arrival"])
            )
            bad_actual = (
                parsed["actual_arrival"].notna()
                & parsed["actual_departure"].notna()
                & (parsed["actual_departure"] < parsed["actual_arrival"])
            )
            if bad_scheduled.any():
                issues["invalid_times"].append(
                    f"bus_events: {int(bad_scheduled.sum())} scheduled departure(s) precede arrival"
                )
            if bad_actual.any():
                issues["invalid_times"].append(
                    f"bus_events: {int(bad_actual.sum())} actual departure(s) precede arrival"
                )

    # Foreign-key/reference checks
    stop_ids = set(stops["stop_id"].dropna().astype(str)) if "stop_id" in stops else set()
    routes = datasets["routes"]
    route_ids = set(routes["route_id"].dropna().astype(str)) if "route_id" in routes else set()

    for col in ["start_stop", "end_stop"]:
        if col in routes.columns:
            missing = routes[col].notna() & ~routes[col].astype(str).isin(stop_ids)
            if missing.any():
                issues["missing_references"].append(
                    f"routes.{col}: {int(missing.sum())} reference(s) not found in stops.csv"
                )

    for name in ["passenger_counts", "bus_events"]:
        df = datasets[name]
        if "route_id" in df.columns:
            missing = df["route_id"].notna() & ~df["route_id"].astype(str).isin(route_ids)
            if missing.any():
                issues["missing_references"].append(
                    f"{name}.route_id: {int(missing.sum())} reference(s) not found in routes.csv"
                )
        if "stop_id" in df.columns:
            missing = df["stop_id"].notna() & ~df["stop_id"].astype(str).isin(stop_ids)
            if missing.any():
                issues["missing_references"].append(
                    f"{name}.stop_id: {int(missing.sum())} reference(s) not found in stops.csv"
                )

    return issues

def print_validation_report(issues: dict[str, list[str]]) -> None:
    """Print a readable validation summary."""
    total = sum(len(messages) for messages in issues.values())
    print(f"Validation complete: {total} issue(s) found.")
    for category, messages in issues.items():
        print(f"\\n{category.replace('_', ' ').title()}:")
        if messages:
            for message in messages:
                print(f"  - {message}")
        else:
            print("  - None")

def validate_project(data_dir=None) -> dict[str, list[str]]:
    """Convenience function: load all CSVs, validate, print, and return issues."""
    if data_dir is None:
        datasets = load_and_check_columns()
    else:
        datasets = load_and_check_columns(data_dir)
    issues = validate_data(datasets)
    print_validation_report(issues)
    return issues

if __name__ == "__main__":
    validate_project()
