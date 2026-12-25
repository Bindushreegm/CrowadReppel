from src.propagation import propagate_delay

result = propagate_delay(
    initial_delay=5,
    additional_delays=[1, 2, 0],
    recovery_per_stop=0.5
)

print("Delay at each stop:", result)