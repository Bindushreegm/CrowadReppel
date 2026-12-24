# CrowdRipple — Data Collection & Validation

## Important data-quality note
- `stops.csv` is intended for mapped OpenStreetMap (OSM) objects.
- OSM mapping does **not** prove that a location is currently served by an active KKRTC bus.
- Route, passenger-count, and event data must not be presented as field-survey observations unless verified independently.
- Any generated test rows must use `data_status=simulated` (and route verification should say `simulated` or `unverified`).

## Collect mapped stops
Open https://overpass-turbo.eu/, paste and run:

```overpass
[out:json][timeout:60];
{{geocodeArea:Ballari, Karnataka, India}}->.searchArea;
(
  node["highway"="bus_stop"](area.searchArea);
  way["highway"="bus_stop"](area.searchArea);
  node["public_transport"="platform"](area.searchArea);
  way["public_transport"="platform"](area.searchArea);
  node["amenity"="bus_station"](area.searchArea);
  way["amenity"="bus_station"](area.searchArea);
);
out center tags;
```

Inspect the results, then use Export → Data → CSV. Preserve the OSM object type and ID.
Normalize the export into `data/stops.csv` with these columns:

`stop_id,name,latitude,longitude,osm_type,osm_id,source,verification_status`

Suggested values:
- `stop_id`: stable ID such as `osm_node_123456`
- `source`: `OpenStreetMap`
- `verification_status`: `mapped_unverified`

For way objects, use the exported center latitude/longitude. Do not label every mapped object as an active KKRTC stop.

## Install dependency
```bash
python -m pip install pandas
```

## Run validation from the repository root
```bash
python -m src.data_validation
```

Or load the datasets in another Python module:
```python
from src.data_loader import load_all_data
from src.data_validation import validate_data

datasets = load_all_data()
issues = validate_data(datasets)
print(issues)
```

Empty CSV templates are intentional until source-backed data is collected. Do not fill them with invented operational facts.
