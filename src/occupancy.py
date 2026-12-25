def calculate_occupancy(data):
    """
    Calculate bus occupancy using:
    Previous Occupancy + Boarding - Alighting
    """

    results = []

    for row in data:
        previous = row["previous_occupancy"]
        boarding = row["boarding"]
        alighting = row["alighting"]

        values = [previous, boarding, alighting]

        if any(not isinstance(x, int) or isinstance(x, bool) or x < 0
               for x in values):
            raise ValueError("Passenger counts must be non-negative integers")

        occupancy = previous + boarding - alighting

        if occupancy < 0:
            raise ValueError("Occupancy cannot be negative")

        new_row = row.copy()
        new_row["occupancy"] = occupancy

        results.append(new_row)

    return results


def calculate_crowding_percentage(occupancy, capacity):
    """Calculate passenger crowding percentage."""

    if not isinstance(occupancy, int) or isinstance(occupancy, bool):
        raise ValueError("Occupancy must be an integer")

    if not isinstance(capacity, int) or isinstance(capacity, bool):
        raise ValueError("Capacity must be an integer")

    if occupancy < 0:
        raise ValueError("Occupancy cannot be negative")

    if capacity <= 0:
        raise ValueError("Capacity must be greater than zero")

    return (occupancy / capacity) * 100
