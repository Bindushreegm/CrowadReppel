"""End-to-end integration tests for CrowdRipple (Members 1-5)."""
import pandas as pd

from src.crowd_delay import calculate_crowd_related_delays, compare_crowd_delay_scenarios
from src.crowding import identify_crowded_buses, identify_crowded_stops
from src.data_validation import validate_data
from src.demo_data import get_simulated_datasets, passenger_counts_to_records
from src.passenger_service import get_route_passenger_summary, travel_advice
from src.propagation import propagate_delay
from src.visualization import (
    plot_bus_occupancy,
    plot_crowded_stops,
    plot_crowding_distribution,
    plot_delay_by_stop,
    plot_delay_propagation,
    plot_intervention_comparison,
    plot_scheduled_vs_actual,
)


def test_simulated_dataset_passes_member1_validation():
    datasets = get_simulated_datasets()
    issues = validate_data(datasets)
    total = sum(len(v) for v in issues.values())
    assert total == 0, f"Expected 0 validation issues, got: {issues}"


def test_member2_and_member3_pipeline_with_visualization():
    datasets = get_simulated_datasets()
    records = passenger_counts_to_records(datasets["passenger_counts"])
    assert len(records) > 0

    crowded_buses = pd.DataFrame(identify_crowded_buses(records))
    crowded_stops = pd.DataFrame(identify_crowded_stops(records))
    assert not crowded_buses.empty
    assert not crowded_stops.empty

    # Charts generate valid Plotly figures
    assert plot_bus_occupancy(crowded_buses) is not None
    assert plot_crowding_distribution(crowded_buses) is not None
    assert plot_crowded_stops(crowded_stops) is not None

    # Delay propagation & interventions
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


def test_passenger_portal_service_integration():
    datasets = get_simulated_datasets()
    summary = get_route_passenger_summary(datasets, "R101")
    assert not summary.empty
    assert "crowding_level" in summary.columns
    assert "propagated_delay" in summary.columns
    assert isinstance(travel_advice("High", 5.0), str)
