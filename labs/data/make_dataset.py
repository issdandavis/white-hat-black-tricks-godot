"""Deterministically regenerate the fictional Harbor State ridership CSV."""
import csv
import datetime
import random
import sys

# Old Clinic is the empty last-bus stop (always 0 riders). Renamed from
# "Harbor End" on Dec 5, 2026, because Harbor End is the town. Matches
# New Bot 1's writing (stop name "Old Clinic").
STOPS = ["Library Loop", "Union Steps", "Cafe Row", "Laundry Corner", "Dorm Gate", "Old Clinic"]


def generate(seed=2026, days=28):
    rng = random.Random(seed)
    rows = []
    start = datetime.date(2026, 9, 1)
    for d in range(days):
        day = start + datetime.timedelta(days=d)
        wd = day.strftime("%a")
        trip = f"{day.isoformat()}-LAST"
        cafe_open = wd in ("Tue", "Wed", "Thu", "Fri", "Sat")
        for stop in STOPS:
            if stop == "Cafe Row":
                true = rng.randint(4, 7) if cafe_open else rng.randint(0, 1)
                broken = rng.random() < 0.7
            elif stop == "Laundry Corner":
                true, broken = rng.randint(1, 2), False
            elif stop == "Old Clinic":
                true, broken = 0, False
            else:
                true, broken = rng.randint(0, 1), False
            rows.append([day.isoformat(), wd, "LAST", trip, "23:50", stop,
                         0 if broken else true, 0 if broken else 1,
                         true if broken else ""])
        # daytime route: busy, so a lazy 'average everything' looks different
        for stop in STOPS[:3]:
            rows.append([day.isoformat(), wd, "DAY", f"{day.isoformat()}-DAY", "13:10", stop,
                         rng.randint(20, 40), 1, ""])
    return rows


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "last_bus_ridership.csv"
    with open(out, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["date", "weekday", "route", "trip_id", "depart", "stop",
                    "boardings", "sensor_ok", "manual_count"])
        w.writerows(generate())
