from src.delay_analysis import calculate_delay, calculate_dwell_time

delay = calculate_delay("09:00", "09:08")

dwell = calculate_dwell_time(10, 5)

print("Bus delay:", delay, "minutes")

print("Passenger service time:", round(dwell, 2), "minutes")