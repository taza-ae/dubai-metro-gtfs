#!/usr/bin/env python3
"""Validate referential integrity and GTFS schema compliance for dubai-metro-gtfs.zip."""

import csv
import io
import sys
import zipfile


def load_table(zf, name):
    with zf.open(name) as f:
        return list(csv.DictReader(io.TextIOWrapper(f, encoding="utf-8")))


def parse_secs(t):
    h, m, s = [int(x) for x in t.split(":")]
    assert 0 <= m < 60 and 0 <= s < 60 and h >= 0
    return h * 3600 + m * 60 + s


def validate(zip_path):
    required = ["agency.txt", "stops.txt", "routes.txt", "calendar.txt", "trips.txt", "stop_times.txt", "feed_info.txt"]
    with zipfile.ZipFile(zip_path, "r") as zf:
        names = set(zf.namelist())
        for req in required:
            assert req in names, f"Missing required GTFS file: {req}"

        agencies = load_table(zf, "agency.txt")
        stops = load_table(zf, "stops.txt")
        routes = load_table(zf, "routes.txt")
        calendar = load_table(zf, "calendar.txt")
        trips = load_table(zf, "trips.txt")
        stop_times = load_table(zf, "stop_times.txt")
        feed_info = load_table(zf, "feed_info.txt")

        agency_ids = {r["agency_id"] for r in agencies}
        stop_ids = set()
        for s in stops:
            assert s["stop_id"] not in stop_ids, f"Duplicate stop_id: {s['stop_id']}"
            stop_ids.add(s["stop_id"])
            lat, lon = float(s["stop_lat"]), float(s["stop_lon"])
            assert 24.5 <= lat <= 25.6 and 54.8 <= lon <= 55.8, f"Out-of-bounds Dubai stop: {s}"

        route_ids = set()
        for r in routes:
            assert r["agency_id"] in agency_ids, f"Orphan agency_id: {r['agency_id']}"
            assert r["route_id"] not in route_ids
            route_ids.add(r["route_id"])

        service_ids = {c["service_id"] for c in calendar}
        for c in calendar:
            assert len(c["start_date"]) == 8 and len(c["end_date"]) == 8 and c["start_date"] <= c["end_date"]

        trip_ids = set()
        for t in trips:
            assert t["route_id"] in route_ids, f"Orphan route_id: {t['route_id']}"
            assert t["service_id"] in service_ids, f"Orphan service_id: {t['service_id']}"
            assert t["trip_id"] not in trip_ids
            trip_ids.add(t["trip_id"])

        by_trip = {}
        for st in stop_times:
            assert st["trip_id"] in trip_ids, f"Orphan trip_id: {st['trip_id']}"
            assert st["stop_id"] in stop_ids, f"Orphan stop_id: {st['stop_id']}"
            arr = parse_secs(st["arrival_time"])
            dep = parse_secs(st["departure_time"])
            assert arr <= dep
            by_trip.setdefault(st["trip_id"], []).append((int(st["stop_sequence"]), arr, dep))

        assert set(by_trip.keys()) == trip_ids, "Some trips have no stop_times"
        for tid, seq in by_trip.items():
            seq.sort(key=lambda x: x[0])
            assert len(seq) >= 2
            for i in range(1, len(seq)):
                assert seq[i][0] > seq[i - 1][0], f"Non-increasing stop_sequence in {tid}"
                assert seq[i][1] >= seq[i - 1][2], f"Backwards time in {tid}"

        assert len(feed_info) == 1 and feed_info[0]["feed_version"]
        print(
            f"GTFS VALIDATION PASS: {len(agencies)} agency, {len(stops)} stops, "
            f"{len(routes)} routes, {len(calendar)} services, {len(trips)} trips, {len(stop_times)} stop_times"
        )


if __name__ == "__main__":
    validate(sys.argv[1] if len(sys.argv) > 1 else "dubai-metro-gtfs.zip")
