from src.interventions import compare_interventions

baseline, intervention = compare_interventions(
    initial_delay=5,
    additional_delays=[1, 2, 0],
    recovery_per_stop=0.5
)

print("Baseline delays:", baseline)
print("Intervention delays:", intervention)