from src.crowd_delay import (
    calculate_crowd_related_delays,
    compare_crowd_delay_scenarios
)

data = [
    {"stop_id": "S1", "previous_occupancy": 20, "boarding": 20, "alighting": 5, "capacity": 40},
    {"stop_id": "S2", "previous_occupancy": 35, "boarding": 10, "alighting": 5, "capacity": 40},
    {"stop_id": "S3", "previous_occupancy": 40, "boarding": 5, "alighting": 15, "capacity": 40}
]

def test_crowd_delay_calculation():
    results = calculate_crowd_related_delays(
        data, initial_delay=5, scheduled_dwell=1, recovery_per_stop=0.5
    )
    assert len(results) == 3
    assert results[0]["occupancy"] == 35
    assert "propagated_delay" in results[0]

def test_intervention_comparison():
    results = compare_crowd_delay_scenarios(
        data, initial_delay=5, scheduled_dwell=1,
        recovery_per_stop=0.5, reduction_fraction=0.25
    )
    assert len(results) == 3
    for row in results:
        assert row["intervention_delay"] <= row["baseline_delay"]
        assert row["delay_saved"] >= 0
