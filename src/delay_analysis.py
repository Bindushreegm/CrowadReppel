from datetime import datetime, timedelta


def calculate_delay(scheduled_time, actual_time):

    scheduled = datetime.strptime(scheduled_time, "%H:%M")
    actual = datetime.strptime(actual_time, "%H:%M")

    if actual < scheduled:
        actual += timedelta(days=1)

    delay = (actual - scheduled).total_seconds() / 60

    return delay
def calculate_dwell_time(boarding, alighting):

    boarding_time = boarding * 3

    alighting_time = alighting * 2

    total_seconds = boarding_time + alighting_time

    dwell_minutes = total_seconds / 60

    return dwell_minutes
def calculate_additional_delay(dwell_time, scheduled_dwell):

    extra_delay = dwell_time - scheduled_dwell

    if extra_delay < 0:
        extra_delay = 0

    return extra_delay