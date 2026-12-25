
from src.crowding import identify_crowded_buses
from src.delay_analysis import (
    calculate_dwell_time,
    calculate_additional_delay
)
from src.propagation import propagate_delay


def calculate_crowd_related_delays(
    data,
    initial_delay,
    scheduled_dwell=1,
    recovery_per_stop=0
):
    bus_results = identify_crowded_buses(data)

    additional_delays = []

    for row in bus_results:
        dwell_time = calculate_dwell_time(
            row["boarding"],
            row["alighting"]
        )

        extra_delay = calculate_additional_delay(
            dwell_time,
            scheduled_dwell
        )

        row["passenger_service_time"] = dwell_time
        row["additional_delay"] = extra_delay

        additional_delays.append(extra_delay)

    propagated_delays = propagate_delay(
        initial_delay,
        additional_delays,
        recovery_per_stop
    )

    for i, row in enumerate(bus_results):
        row["propagated_delay"] = propagated_delays[i]

    return bus_results

def compare_crowd_delay_scenarios(
    data,
    initial_delay,
    scheduled_dwell=1,
    recovery_per_stop=0,
    reduction_fraction=0.25
):
    results = calculate_crowd_related_delays(
        data,
        initial_delay,
        scheduled_dwell,
        recovery_per_stop
    )

    additional_delays = [
        row["additional_delay"] for row in results
    ]

    baseline, intervention = compare_interventions(
        initial_delay,
        additional_delays,
        recovery_per_stop,
        reduction_fraction
    )

    for i, row in enumerate(results):
        row["baseline_delay"] = baseline[i]
        row["intervention_delay"] = intervention[i]
        row["delay_saved"] = baseline[i] - intervention[i]

    return results

from src.interventions import compare_interventions
