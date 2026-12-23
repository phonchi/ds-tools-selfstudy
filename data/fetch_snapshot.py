"""Create the frozen course snapshot. Run once per offering: python3 data/fetch_snapshot.py

Sources
  Fremont Bridge hourly counts: City of Seattle, data.seattle.gov/d/65db-xm6k (Public Domain)
  Daily weather: Open-Meteo Historical Weather API, open-meteo.com (CC BY 4.0)
"""
import csv, hashlib, json, pathlib, urllib.parse, urllib.request

START, END = "2012-10-03", "2026-11-30"
RAW = pathlib.Path(__file__).resolve().parent.parent / "starter/data/raw"

def get(url):
    with urllib.request.urlopen(url, timeout=180) as r:
        return r.read().decode()

q = {"$select": "date,fremont_bridge,fremont_bridge_nb,fremont_bridge_sb",
     "$where": f"date >= '{START}T00:00:00' and date <= '{END}T23:59:59'",
     "$order": "date,:id", "$limit": "500000"}
rows = list(csv.reader(get("https://data.seattle.gov/resource/65db-xm6k.csv?" + urllib.parse.urlencode(q)).splitlines()))
with open(RAW / "fremont_hourly.csv", "w", newline="") as f:
    w = csv.writer(f, lineterminator="\n"); w.writerow(["timestamp", "total", "nb", "sb"])
    for t, *v in rows[1:]:
        w.writerow([t[:16].replace("T", " ")] + v)

vars_ = ["temperature_2m_max", "temperature_2m_min", "precipitation_sum", "wind_speed_10m_max"]
u = "https://archive-api.open-meteo.com/v1/archive?" + urllib.parse.urlencode(
    {"latitude": 47.6480, "longitude": -122.3497, "start_date": START, "end_date": END,
     "daily": ",".join(vars_), "timezone": "America/Los_Angeles"})
d = json.loads(get(u))["daily"]
with open(RAW / "weather_daily.csv", "w", newline="") as f:
    w = csv.writer(f, lineterminator="\n"); w.writerow(["date", "tmax_c", "tmin_c", "precip_mm", "wind_kmh"])
    w.writerows(zip(d["time"], *[d[v] for v in vars_]))

meta = {"start": START, "end": END, "files": {p.name: hashlib.sha256(p.read_bytes()).hexdigest()
        for p in sorted(RAW.glob("*.csv"))}}
(RAW / "SNAPSHOT.json").write_text(json.dumps(meta, indent=2) + "\n")
print(meta)
