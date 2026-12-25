
# CrowdRipple – Transport Data Collection & Validation

## 1. Module Overview

This module collects, organises and validates geographical and transport-related information for Ballari city, Karnataka.

It provides structured datasets and reusable Python functions for the CrowdRipple application.

## 2. Geographical Scope

- City: Ballari
- District: Ballari
- State: Karnataka
- Country: India

## 3. Dataset Organisation

All transport datasets are stored in the `data/` directory.

### 3.1 stops.csv

Stores mapped geographical information about transport stops.

Columns:
- stop_id
- stop_name
- latitude
- longitude
- source
- verification_status

### 3.2 routes.csv

Stores available transport route information.

Columns:
- route_id
- route_name
- start_stop
- end_stop
- operator
- verification_status

### 3.3 route_stops.csv

Stores the relationship between routes and stops.

Columns:
- route_id
- stop_id
- stop_sequence

### 3.4 passenger_counts.csv

Stores passenger occupancy information.

Columns:
- bus_id
- route_id
- stop_id
- boarding
- alighting
- occupancy
- capacity
- data_status

### 3.5 bus_events.csv

Stores bus arrival event information.

Columns:
- bus_id
- route_id
- stop_id
- scheduled_arrival
- actual_arrival
- data_status

## 4. Data Sources

OpenStreetMap (OSM) is used to collect mapped geographical transport information.

Additional route information is included only where reliable information is available.

## 5. Data Validation

File: `src/data_validation.py`

The validation module checks:
- Missing values.
- Duplicate stop IDs.
- Invalid geographical coordinates.
- Invalid passenger counts.
- Missing route references.
- Missing stop references.
- Dataset consistency.

## 6. Data Loading

File: `src/data_loader.py`

The data-loading module:
- Loads CSV files using Pandas.
- Provides datasets for other project modules.
- Handles missing files.
- Checks missing or incorrect columns.

## 7. Data Quality and Limitations

The project distinguishes between:

- Verified data.
- OpenStreetMap-mapped data.
- Unverified data.
- Simulated data.

Important:
- An OSM-mapped stop does not confirm active KKRTC bus service.
- Simulated passenger counts must not be presented as actual observations.
- Unverified routes must not be presented as confirmed operating routes.
- Field-survey data is not currently available.

## 8. Integration

The transport datasets support:

1. Occupancy and crowding analysis.
2. Delay propagation analysis.
3. Intervention simulation.
4. Passenger portal.
5. Authority dashboard.

## 9. Module Information

**Project:** CrowdRipple

**Module:** Transport Data Collection & Validation

**Location:** Ballari, Karnataka, India

**GitHub Branch:** `feature/data-validation`
