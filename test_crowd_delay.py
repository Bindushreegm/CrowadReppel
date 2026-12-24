
from src.crowd_delay import calculate_crowd_related_delays

data = [
    {
        "stop_id": "S1",
        "previous_occupancy": 20,
        "boarding": 20,
        "alighting": 5,
        "capacity": 40
    },
    {
        "stop_id": "S2",
        "previous_occupancy": 35,
        "boarding": 10,
        "alighting": 5,
        "capacity": 40
    },
    {
        "stop_id": "S3",
        "previous_occupancy": 40,
        "boarding": 5,
        "alighting": 15,
        "capacity": 40
    }
]

results = calculate_crowd_related_delays(
    data=data,
    initial_delay=5,
    scheduled_dwell=1,
    recovery_per_stop=0.5
)

for row in results:
    print(
        row["stop_id"],
        "| Occupancy:", row["occupancy"],
        "| Crowding:", row["crowding_level"],
        "| Additional delay:", round(row["additional_delay"], 2),
        "| Propagated delay:", round(row["propagated_delay"], 2)
    )
