#!/usr/bin/env python3
"""Build the reference schedule of dubai-metro-gtfs.

Reads reference/patterns.csv (the order of stops and the assumed minutes between them) and
reference/service.csv (the operating hours RTA publishes and the assumed interval between trains),
writes agency, routes, calendar, trips, stop_times, feed_info and attributions into gtfs/, and packs
gtfs/ into dubai-metro-gtfs.zip. gtfs/stops.txt and gtfs/translations.txt are tables kept by hand
from taza-ae/dubai-metro and are packed as they are.

The times are a reference schedule, not the operator's timetable: a train leaves each end of a line
at a fixed interval from the opening time, and the last train is the last one that reaches its final
stop by the closing time.
"""
import csv, os, zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
G = os.path.join(ROOT, "gtfs")
START, END, VERSION = "20261225", "20271231", "2026.12.25-reference"
HEADWAY = {"MRed": 10, "MGrn": 8, "T1": 10}          # minutes between trains of one pattern
NOTE = "Reference schedule by Taza from published operating hours; not the operator's timetable."
DAYS = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]
FILES = ["agency.txt", "stops.txt", "routes.txt", "calendar.txt", "trips.txt", "stop_times.txt", "feed_info.txt",
         "translations.txt", "attributions.txt"]


def minutes(t):
    h, m = t.split(":")
    return int(h) * 60 + int(m)


def clock(m):
    return "%02d:%02d:00" % (m // 60, m % 60)


def write(name, header, rows):
    with open(os.path.join(G, name), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)


def main():
    patterns = {}
    for r in csv.DictReader(open(os.path.join(ROOT, "reference", "patterns.csv"), encoding="utf-8")):
        p = patterns.setdefault(r["pattern_id"], dict(route=r["route_id"], direction=r["direction_id"],
                                headsign=r["trip_headsign"], offset=int(r["start_offset_min"]), stops=[]))
        p["stops"].append((int(r["stop_sequence"]), r["stop_id"], int(r["minutes_from_start"])))
    services = list(csv.DictReader(open(os.path.join(ROOT, "reference", "service.csv"), encoding="utf-8")))

    write("agency.txt", ["agency_id", "agency_name", "agency_url", "agency_timezone", "agency_lang"],
          [["RTA", "Roads and Transport Authority (RTA)", "https://www.rta.ae/", "Asia/Dubai", "en"]])
    write("routes.txt", ["route_id", "agency_id", "route_short_name", "route_long_name", "route_desc", "route_type",
                         "route_color", "route_text_color", "route_sort_order"],
          [["MRed", "RTA", "Red", "Dubai Metro Red Line", NOTE, 1, "E21B22", "FFFFFF", 1],
           ["MGrn", "RTA", "Green", "Dubai Metro Green Line", NOTE, 1, "009A44", "FFFFFF", 2],
           ["T1", "RTA", "Tram", "Dubai Tram", NOTE, 0, "F37021", "FFFFFF", 3]])
    write("calendar.txt", ["service_id"] + DAYS + ["start_date", "end_date"],
          [[s["service_id"]] + [int(d in s["days"].split()) for d in DAYS] + [START, END] for s in services])
    write("feed_info.txt", ["feed_publisher_name", "feed_publisher_url", "feed_lang", "default_lang", "feed_start_date",
                            "feed_end_date", "feed_version", "feed_contact_email", "feed_contact_url"],
          [["Taza", "https://taza.ae/", "en", "en", START, END, VERSION, "info@taza.ae",
            "https://github.com/taza-ae/dubai-metro-gtfs"]])
    write("attributions.txt", ["attribution_id", "organization_name", "is_producer", "is_operator", "is_authority",
                               "attribution_url", "attribution_email"],
          [["taza", "Taza (community reference schedule, not the operator's feed)", 1, 0, 0,
            "https://github.com/taza-ae/dubai-metro-gtfs", "info@taza.ae"],
           ["rta", "Roads and Transport Authority (RTA)", 0, 1, 1, "https://www.rta.ae/", ""]])

    trips, times = [], []
    for s in services:
        first, close = minutes(s["first_departure"]), minutes(s["closing_time"])
        for pid, p in patterns.items():
            if p["route"] not in s["routes"].split():
                continue
            run, n, t = p["stops"][-1][2], 0, first + p["offset"]
            while t + run <= close:
                n += 1
                tid = "%s_%s_%04d" % (s["service_id"], pid, n)
                trips.append([p["route"], s["service_id"], tid, p["headsign"], p["direction"]])
                times += [[tid, clock(t + m), clock(t + m), stop, seq, 0] for seq, stop, m in p["stops"]]
                t += HEADWAY[p["route"]]
    write("trips.txt", ["route_id", "service_id", "trip_id", "trip_headsign", "direction_id"], trips)
    write("stop_times.txt", ["trip_id", "arrival_time", "departure_time", "stop_id", "stop_sequence", "timepoint"], times)

    with zipfile.ZipFile(os.path.join(ROOT, "dubai-metro-gtfs.zip"), "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for name in FILES:
            info = zipfile.ZipInfo(name, date_time=(2026, 12, 25, 0, 0, 0))   # fixed date: the same input gives the same zip
            info.compress_type, info.external_attr = zipfile.ZIP_DEFLATED, 0o644 << 16
            z.writestr(info, open(os.path.join(G, name), "rb").read())
    print("built: %d trips, %d stop_times rows" % (len(trips), len(times)))


if __name__ == "__main__":
    main()
