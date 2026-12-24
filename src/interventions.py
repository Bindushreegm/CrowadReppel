
from src.propagation import propagate_delay


def compare_interventions(
    initial_delay,
    additional_delays,
    recovery_per_stop=0,
    reduction_fraction=0.5
):
    """
    Compare normal operations with an intervention.

    reduction_fraction represents the assumed reduction
    in additional passenger-service delays.

    Example:
    0.5 = 50% reduction
    0.25 = 25% reduction
    """

    if not isinstance(reduction_fraction, (int, float)):
        raise ValueError("Reduction must be numeric")

    if not 0 <= reduction_fraction <= 1:
        raise ValueError("Reduction must be between 0 and 1")

    if any(delay < 0 for delay in additional_delays):
        raise ValueError("Additional delays cannot be negative")

    # Scenario 1: Normal bus operations
    baseline = propagate_delay(
        initial_delay,
        additional_delays,
        recovery_per_stop
    )

    # Scenario 2: Operational intervention
    reduced_delays = []

    for delay in additional_delays:
        new_delay = delay * (1 - reduction_fraction)
        reduced_delays.append(new_delay)

    intervention = propagate_delay(
        initial_delay,
        reduced_delays,
        recovery_per_stop
    )

    return baseline, intervention
