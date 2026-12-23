
from src.propagation import propagate_delay


def compare_interventions(initial_delay, additional_delays, recovery_per_stop=0):

    # Normal situation
    baseline = propagate_delay(
        initial_delay,
        additional_delays,
        recovery_per_stop
    )

    # Intervention reduces additional delays by 50%
    reduced_delays = []

    for delay in additional_delays:
        reduced_delays.append(delay * 0.5)

    intervention = propagate_delay(
        initial_delay,
        reduced_delays,
        recovery_per_stop
    )

    return baseline, intervention
