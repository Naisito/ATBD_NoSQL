import pandas as pd
from pymongo import MongoClient
from geopy.geocoders import Nominatim
import time

# --- Conexión a MongoDB ---
client = MongoClient("mongodb://localhost:27017/")
db = client["EarthquakeDB"]

db.earthquakes.drop()
db.countries.drop()
db.zones.drop()

# --- Leer CSV (solo 100 primeros) ---
df = pd.read_csv("earthquake_data_tsunami.csv").head(100)

# Normalizar nombres de columnas (para no depender del formato exacto)
df.columns = [c.strip().lower().replace(" ", "_") for c in df.columns]

# Detectar nombres de columnas relevantes
def find_col(keyword):
    matches = [c for c in df.columns if keyword in c]
    return matches[0] if matches else None

lat_col = find_col("lat")
lon_col = find_col("lon")
depth_col = find_col("depth")
mw_col = find_col("mw")
zone_col = find_col("zone")
event_time_col = find_col("event") or find_col("date")
potential_col = find_col("potential")
height_col = find_col("height")
distance_col = find_col("distance")

# --- Obtener país y región reales con geopy ---
geolocator = Nominatim(user_agent="geoapi", timeout=10)

def get_location(lat, lon):
    try:
        loc = geolocator.reverse((lat, lon), language="en")
        if loc and "address" in loc.raw:
            a = loc.raw["address"]
            return a.get("country"), a.get("state")
    except Exception:
        pass
    return None, None

countries, regions = [], []
print("Obteniendo país y región de los 100 registros (puede tardar un poco)...")
for i, row in df.iterrows():
    lat = row[lat_col]
    lon = row[lon_col]
    c, r = get_location(lat, lon)
    countries.append(c)
    regions.append(r)

df["country"] = countries
df["region"] = regions

# --- Clasificar profundidad ---
def depth_class(x):
    try:
        if x < 70:
            return "shallow"
        elif x < 300:
            return "intermediate"
        else:
            return "deep"
    except:
        return None

if depth_col:
    df["depth_class"] = df[depth_col].apply(depth_class)
else:
    df["depth_class"] = None

# --- Crear documentos ---
docs = []
for _, r in df.iterrows():
    doc = {
        "event_time": pd.to_datetime(r.get(event_time_col, None), errors="coerce"),
        "location": {
            "latitude": r.get(lat_col, None),
            "longitude": r.get(lon_col, None),
            "country": r.get("country", None),
            "region": r.get("region", None),
            "zone": r.get(zone_col, None)
        },
        "parameters": {
            "depth_km": r.get(depth_col, None),
            "depth_class": r.get("depth_class", None),
            "mw": r.get(mw_col, None),
        },
        "tsunami": {
            "potential": bool(r.get(potential_col, False)),
            "tsunami_height_m": r.get(height_col, None),
            "distance_to_coast_km": r.get(distance_col, None)
        }
    }
    docs.append(doc)

db.earthquakes.insert_many(docs)
print(f"{len(docs)} terremotos insertados en 'earthquakes'.")

# --- Resumen por país ---
if depth_col and "country" in df.columns:
    summary = (
        df.groupby("country")
          .agg({depth_col: "mean"})
          .rename(columns={depth_col: "avg_depth_km"})
          .reset_index()
    )
    db.countries.insert_many(summary.to_dict("records"))
    print("Colección 'countries' creada.")

# --- Resumen por zona ---
if zone_col:
    zones = (
        df.groupby(zone_col)
          .agg({depth_col: "mean"})
          .rename(columns={depth_col: "avg_depth_km"})
          .reset_index()
    )
    db.zones.insert_many(zones.to_dict("records"))
    print("Colección 'zones' creada.")
