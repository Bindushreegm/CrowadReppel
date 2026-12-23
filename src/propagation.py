def propagate_delay(initial_delay, additional_delays, recovery_per_stop=0):

    current_delay = initial_delay

    delay_results = []

    for extra_delay in additional_delays:

        current_delay = current_delay + extra_delay - recovery_per_stop

        if current_delay < 0:
            current_delay = 0

        delay_results.append(current_delay)

    return delay_results