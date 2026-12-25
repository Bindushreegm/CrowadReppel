from collections import defaultdict

from src.occupancy import (
    calculate_occupancy,
    calculate_crowding_percentage
)


def classify_crowding(percentage):
    """Classify bus crowding based on percentage."""

    if not isinstance(percentage, (int, float)):
        raise ValueError("Percentage must be numeric")

    if percentage < 0:
        raise ValueError("Percentage cannot be negative")

    if percentage <= 40:
        return "Low"
    elif percentage <= 70:
        return "Moderate"
    elif percentage <= 90:
        return "High"
    elif percentage <= 100:
        return "Very high"
    else:
        return "Over capacity"


def identify_crowded_buses(data):
    """Identify buses and their crowding levels."""

    results = calculate_occupancy(data)
    crowded_buses = []

    for row in results:
        percentage = calculate_crowding_percentage(
            row["occupancy"],
            row["capacity"]
        )

        result = row.copy()
        result["crowding_percentage"] = percentage
        result["crowding_level"] = classify_crowding(percentage)

        crowded_buses.append(result)

    return crowded_buses


def identify_crowded_stops(data):
    """Calculate passenger demand at each stop."""

    stop_demand = defaultdict(int)

    for row in data:
        stop_id = row["stop_id"]
        boarding = row["boarding"]

        if (not isinstance(boarding, int)
                or isinstance(boarding, bool)
                or boarding < 0):
            raise ValueError("Invalid boarding count")

        stop_demand[stop_id] += boarding

    results = []

    for stop, demand in stop_demand.items():
        results.append({
            "stop_id": stop,
            "total_boarding": demand
        })

    return sorted(
        results,
        key=lambda x: x["total_boarding"],
        reverse=True
    )
