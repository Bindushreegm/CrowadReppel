"""End-to-end integration tests for CrowdRipple (Ballari City, Members 1-5)."""
import pandas as pd

from src.auth import authenticate
from src.crowd_delay import calculate_crowd_related_delays, compare_crowd_delay_scenarios
from src.crowding import identify_crowded_buses, identify_crowded_stops
from src.data_validation import validate_data
from src.demo_data import (
    check_ballari_bounds,
    classify_dataset_source,
    get_simulated_datasets,
    passenger_counts_to_records,
)
from src.passenger_service import get_route_passenger_summary, travel_advice
from src.propagation import propagate_delay
from src.visualization import (
    plot_ballari_map,
    plot_bus_occupancy,
    plot_crowded_stops,
    plot_crowding_distribution,
    plot_delay_by_stop,
    plot_delay_propagation,
    plot_intervention_comparison,
    plot_scenario_averages,
)


def test_role_authentication():
    p_user = authenticate("passenger", "pass123", required_role="passenger")
    assert p_user is not None and p_user["role"] == "passenger"
    # Passenger cannot pass admin role gate
    assert authenticate("passenger", "pass123", required_role="admin") is None

    a_user = authenticate("admin", "ballari2026", required_role="admin")
    assert a_user is not None and a_user["role"] == "admin"
    assert authenticate("admin", "wrongpass", required_role="admin") is None


def test_simulated_ballari_dataset_passes_validation_and_bounds():
    datasets = get_simulated_datasets()
    assert set(datasets.keys()) == {"stops", "routes", "route_stops", "passenger_counts", "bus_events"}
    issues = validate_data(datasets)
    total = sum(len(v) for v in issues.values())
    assert total == 0, f"Expected 0 validation issues, got: {issues}"
    assert check_ballari_bounds(datasets["stops"]) == []
    assert "simulated" in classify_dataset_source(datasets).lower()

    # Out-of-Ballari stop should trigger geographic warning
    far_stop = pd.DataFrame([{"stop_id": "X1", "latitude": 12.9716, "longitude": 77.5946}])
    assert len(check_ballari_bounds(far_stop)) == 1


def test_member2_and_member3_pipeline_with_visualization():
    datasets = get_simulated_datasets()
    records = passenger_counts_to_records(datasets["passenger_counts"])
    assert len(records) > 0

    crowded_buses = pd.DataFrame(identify_crowded_buses(records))
    crowded_stops = pd.DataFrame(identify_crowded_stops(records))
    assert not crowded_buses.empty
    assert not crowded_stops.empty

    assert plot_bus_occupancy(crowded_buses) is not None
    assert plot_crowding_distribution(crowded_buses) is not None
    assert plot_crowded_stops(crowded_stops) is not None
    assert plot_ballari_map(datasets["stops"], crowded_stops) is not None

    bus_records = [r for r in records if r["bus_id"] == "B101"]
    prop_df = pd.DataFrame(calculate_crowd_related_delays(bus_records, initial_delay=3.0))
    assert "propagated_delay" in prop_df.columns
    assert plot_delay_by_stop(prop_df) is not None
    assert plot_delay_propagation(prop_df) is not None

    sim_df = pd.DataFrame(
        compare_crowd_delay_scenarios(
            bus_records,
            initial_delay=5.0,
            scheduled_dwell=1.0,
            recovery_per_stop=0.5,
            reduction_fraction=0.4,
        )
    )
    sim_df["normal_delay"] = sim_df["baseline_delay"]
    sim_df["additional_bus_delay"] = sim_df["intervention_delay"]
    sim_df["dispatch_adjustment_delay"] = propagate_delay(
        initial_delay=3.5,
        additional_delays=sim_df["additional_delay"].tolist(),
        recovery_per_stop=1.0,
    )
    assert plot_intervention_comparison(sim_df) is not None
    summary = pd.DataFrame([
        {"Short Name": "Normal", "Avg Delay (min)": 4.0},
        {"Short Name": "Additional Bus", "Avg Delay (min)": 3.0},
    ])
    assert plot_scenario_averages(summary) is not None


def test_passenger_portal_service_integration():
    datasets = get_simulated_datasets()
    summary = get_route_passenger_summary(datasets, "R101")
    assert not summary.empty
    assert "crowding_level" in summary.columns
    assert "propagated_delay" in summary.columns
    assert isinstance(travel_advice("High", 5.0), str)
