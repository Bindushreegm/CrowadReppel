"""CSV loading utilities for CrowdRipple."""
from pathlib import Path
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / "data"

EXPECTED_COLUMNS = {
    "stops": ["stop_id", "name", "latitude", "longitude", "osm_type", "osm_id", "source", "verification_status"],
    "routes": ["route_id", "route_name", "start_stop", "end_stop", "operator", "verification_status", "source"],
    "passenger_counts": ["bus_id", "route_id", "stop_id", "observation_time", "boarding", "alighting", "occupancy", "capacity", "data_status"],
    "bus_events": ["bus_id", "route_id", "stop_id", "scheduled_arrival", "actual_arrival", "scheduled_departure", "actual_departure", "data_status"],
}

def load_csv(filename: str, data_dir: Path = DATA_DIR) -> pd.DataFrame:
    """Load one CSV by filename and fail clearly if it is missing."""
    path = Path(data_dir) / filename
    if not path.exists():
        raise FileNotFoundError(f"Required data file not found: {path}")
    return pd.read_csv(path)

def load_all_data(data_dir: Path = DATA_DIR) -> dict[str, pd.DataFrame]:
    """Load all four CrowdRipple datasets."""
    return {name: load_csv(f"{name}.csv", data_dir) for name in EXPECTED_COLUMNS}

def load_and_check_columns(data_dir: Path = DATA_DIR) -> dict[str, pd.DataFrame]:
    """Load datasets and verify that required columns are present."""
    datasets = load_all_data(data_dir)
    for name, required in EXPECTED_COLUMNS.items():
        missing = [column for column in required if column not in datasets[name].columns]
        if missing:
            raise ValueError(f"{name}.csv is missing required columns: {missing}")
    return datasets
