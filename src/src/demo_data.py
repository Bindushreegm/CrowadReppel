
from pathlib import Path
import pandas as pd

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def load_initial_datasets():
    files = {
        "stops": "stops.csv",
        "routes": "routes.csv",
        "route_stops": "route_stops.csv",
        "passenger_counts": "passenger_counts.csv",
        "bus_events": "bus_events.csv",
    }

    datasets = {}

    for key, filename in files.items():
        file_path = DATA_DIR / filename

        if file_path.exists():
            datasets[key] = pd.read_csv(file_path)
        else:
            datasets[key] = pd.DataFrame()

    # Clearly identify whether passenger data is available.
    if datasets["passenger_counts"].empty:
        source_label = "No passenger observations available"
    elif "data_status" in datasets["passenger_counts"].columns:
        statuses = datasets["passenger_counts"]["data_status"].dropna().astype(str).str.lower()
        if not statuses.empty and statuses.eq("simulated").all():
            source_label = "Simulated demonstration dataset"
        else:
            source_label = "Passenger dataset — check individual data_status values"
    else:
        source_label = "Passenger dataset — verification status unavailable"

    return datasets, source_label
