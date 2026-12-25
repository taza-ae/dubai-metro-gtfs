#!/usr/bin/env python3
"""Check dubai-metro-gtfs.zip: files and fields of the GTFS Schedule reference that this feed uses,
references between the tables, times, and that the zip equals the gtfs/ folder.

    python3 scripts/validate_gtfs.py                       # the zip and the folder
    python3 scripts/validate_gtfs.py --stations PATH_OR_URL  # also compare the stops with network/stations.csv of taza-ae/dubai-metro

This is the repository's own check. It is not the MobilityData GTFS validator.
"""
import csv, io, os, re, sys, urllib.request, zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REQUIRED = {
    "agency.txt": ["agency_id", "agency_name", "agency_url", "agency_timezone"],
    "stops.txt": ["stop_id", "stop_name", "stop_lat", "stop_lon"],
    "routes.txt": ["route_id", "agency_id", "route_short_name", "route_long_name", "route_type"],
    "calendar.txt": ["service_id", "monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday",
                     "start_date", "end_date"],
    "trips.txt": ["route_id", "service_id", "trip_id"],
    "stop_times.txt": ["trip_id", "arrival_time", "departure_time", "stop_id", "stop_sequence"],
    "feed_info.txt": ["feed_publisher_name", "feed_publisher_url", "feed_lang", "feed_start_date", "feed_end_date",
                      "feed_version"],
    "translations.txt": ["table_name", "field_name", "language", "translation", "record_id"],
    "attributions.txt": ["organization_name"],
}
errors = []


def check(ok, message):
    if not ok:
        errors.append(message)


def secs(t):
    check(re.fullmatch(r"\d{2}:[0-5]\d:[0-5]\d", t) is not None, "bad time " + t)
    h, m, s = (int(x) for x in t.split(":"))
    return h * 3600 + m * 60 + s


def main():
    args = sys.argv[1:]
    stations = args[args.index("--stations") + 1] if "--stations" in args else None
    zf = zipfile.ZipFile(os.path.join(ROOT, "dubai-metro-gtfs.zip"))
    check(sorted(zf.namelist()) == sorted(REQUIRED), "files in the zip: %s" % zf.namelist())
    check(sorted(os.listdir(os.path.join(ROOT, "gtfs"))) == sorted(zf.namelist()), "gtfs/ and the zip hold different files")
    T = {}
    for name, fields in REQUIRED.items():
        raw = zf.read(name)
        check(raw == open(os.path.join(ROOT, "gtfs", name), "rb").read(), name + " differs between gtfs/ and the zip")
        check(not raw.startswith(b"\xef\xbb\xbf") and b"\r" not in raw, name + ": BOM or CR line ends")
        rows = list(csv.DictReader(io.StringIO(raw.decode("utf-8"))))
        check(rows and all(f in rows[0] for f in fields), name + ": missing fields")
        check(all(v is not None and v == v.strip() for r in rows for v in r.values()), name + ": ragged row or stray spaces")
        T[name[:-4]] = rows

    agencies = {a["agency_id"] for a in T["agency"]}
    stops = {s["stop_id"]: s for s in T["stops"]}
    check(len(stops) == len(T["stops"]), "duplicate stop_id")
    for s in T["stops"]:
        check(24.9 <= float(s["stop_lat"]) <= 25.35 and 55.0 <= float(s["stop_lon"]) <= 55.45, "stop outside Dubai: " + s["stop_id"])
        check(s["stop_name"] != "", "stop without a name")
    routes = {r["route_id"]: r for r in T["routes"]}
    for r in T["routes"]:
        check(r["agency_id"] in agencies, "route with unknown agency")
        check(r["route_type"] in ("0", "1"), "route_type")
        check(re.fullmatch(r"[0-9A-F]{6}", r["route_color"]) is not None, "route_color")
    services = {c["service_id"] for c in T["calendar"]}
    for c in T["calendar"]:
        check(re.fullmatch(r"\d{8}", c["start_date"]) and re.fullmatch(r"\d{8}", c["end_date"]) and c["start_date"] <= c["end_date"], "calendar dates")
    days = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]
    for route_set in (("MRed", "MGrn"), ("T1",)):   # every day of the week is served once and only once per route
        used = {t["service_id"] for t in T["trips"] if t["route_id"] in route_set}
        for d in days:
            check(sum(int(c[d]) for c in T["calendar"] if c["service_id"] in used) == 1, "%s: %s not served exactly once" % (route_set, d))
    f = T["feed_info"]
    check(len(f) == 1 and f[0]["feed_start_date"] <= f[0]["feed_end_date"] and f[0]["feed_version"] != "", "feed_info")
    check(all(c["start_date"] >= f[0]["feed_start_date"] and c["end_date"] <= f[0]["feed_end_date"] for c in T["calendar"]), "calendar outside the feed dates")

    trips = {t["trip_id"]: t for t in T["trips"]}
    check(len(trips) == len(T["trips"]), "duplicate trip_id")
    for t in T["trips"]:
        check(t["route_id"] in routes and t["service_id"] in services, "trip with unknown route or service: " + t["trip_id"])
        check(t["direction_id"] in ("0", "1") and t["trip_headsign"] != "", "trip direction or headsign")
    by_trip = {}
    for st in T["stop_times"]:
        check(st["trip_id"] in trips and st["stop_id"] in stops, "stop_time with unknown trip or stop")
        by_trip.setdefault(st["trip_id"], []).append((int(st["stop_sequence"]), secs(st["arrival_time"]), secs(st["departure_time"]), st["stop_id"]))
    check(set(by_trip) == set(trips), "trips without stop_times")
    used_stops = set()
    for tid, seq in by_trip.items():
        check(seq == sorted(seq) and len(seq) >= 2, "stop_sequence order in " + tid)
        for a, b in zip(seq, seq[1:]):
            check(b[0] > a[0] and b[1] > a[2] and a[1] <= a[2], "time not increasing in " + tid)
            check(a[3] != b[3], "same stop twice in a row in " + tid)
        used_stops.update(s[3] for s in seq)
    check(used_stops == set(stops), "stops never served: %s" % sorted(set(stops) - used_stops))
    for tr in T["translations"]:
        check(tr["table_name"] == "stops" and tr["field_name"] == "stop_name" and tr["language"] == "ar"
              and tr["record_id"] in stops and tr["translation"] != "", "translation row: %s" % tr)
    check(len({tr["record_id"] for tr in T["translations"]}) == len(T["translations"]), "two translations of one stop")

    note = ""
    if stations:
        text = urllib.request.urlopen(stations).read().decode("utf-8") if stations.startswith("http") else open(stations, encoding="utf-8").read()
        src = {r["station_id"]: r for r in csv.DictReader(io.StringIO(text)) if r["status"] == "open"}
        check(set(src) == set(stops), "stops differ from the open stations of dubai-metro")
        for k, r in src.items():
            s = stops.get(k)
            if s:
                check(s["stop_name"] == r["name_en"], "name differs: " + k)
                check(abs(float(s["stop_lat"]) - float(r["lat"])) < 1e-6 and abs(float(s["stop_lon"]) - float(r["lon"])) < 1e-6, "position differs: " + k)
        ar = {k: r["name_ar"] for k, r in src.items() if r["name_ar"]}
        check(ar == {tr["record_id"]: tr["translation"] for tr in T["translations"]}, "Arabic names differ from dubai-metro")
        note = ", stops equal to %d open stations of dubai-metro" % len(src)

    if errors:
        print("FAILED, %d problems" % len(errors))
        for e in sorted(set(errors))[:40]:
            print(" -", e)
        sys.exit(1)
    print("OK: %d agency, %d routes, %d stops, %d services, %d trips, %d stop_times rows, %d Arabic stop names%s"
          % (len(agencies), len(routes), len(stops), len(services), len(trips), len(T["stop_times"]), len(T["translations"]), note))


if __name__ == "__main__":
    main()
