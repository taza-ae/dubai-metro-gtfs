# Dubai Metro & Tram Static GTFS Feed (`dubai-metro-gtfs`)

Direct static GTFS ZIP URL (permanent HTTPS):
**https://taza-ae.github.io/dubai-metro-gtfs/dubai-metro-gtfs.zip**

Web overview: **https://taza-ae.github.io/dubai-metro-gtfs/**
Open data documentation: **https://taza.ae/open-data/dubai-metro/**

## Coverage

- **64 open stations** verified from [`taza-ae/dubai-metro`](https://github.com/taza-ae/dubai-metro) (`network/stations.csv` + `network/lines.geojson`)
- **3 routes:**
  - `MRed` — Dubai Metro Red Line (Centrepoint ↔ Expo 2020 & Life Pharmacy branches)
  - `MGrn` — Dubai Metro Green Line (e& ↔ Creek)
  - `T1` — Dubai Tram (Al Sufouh ↔ Dubai Marina / JBR loop)
- **Arabic station translations:** `translations.txt` (29 verified Arabic station names)
- **2,420 trips** and **60,658 `stop_times` rows** across 3 service calendars (`MON_THU_SAT`, `FRI`, `SUN`)

## Schedule Disclosure (Reference Headways)

Departure and arrival times are **indicative reference intervals** derived from published RTA operating windows and segment distances (5 min combined Red trunk / 10 min per Red branch, 8 min Green, 10 min Tram). They are intended for routing prototypes, accessibility analysis, and catalog integration where a permanent direct GTFS URL is required. This status is declared explicitly in `feed_info.txt` (`feed_version=2026.12-indicative-headways`).

## Validation

```bash
python3 scripts/validate_gtfs.py dubai-metro-gtfs.zip
```

## License & Contact

CC BY 4.0 (station attributes and reference schedule) by **Taza** (`info@taza.ae`, https://taza.ae/open-data/).
