"""Example runner for geolocation using OSM (geopy + folium).

This script geocodes a few example places and writes an HTML map to `Proyecto/static/maps/map.html`.
"""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

try:
    from Proyecto.geolocation import geocode, create_map
except Exception as e:
    print("Failed to import geolocation module:", e)
    raise


# Demo points inside Panama (coordinates + labels) to avoid external geocoding for examples
places = [
    ("", "Centro de Salud San Felipe, Ciudad de Panamá"),
    ("", "Farmacia Central, Ciudad de Panamá"),
    ("", "Farmacia La Loceria, Ciudad de Panamá"),
]

# Use direct coordinates for Panama demo to avoid extra geocode calls
demo_coords = [
    (8.982379, -79.519870, "Centro de Salud San Felipe, Ciudad de Panamá"),
    (8.986111, -79.518056, "Farmacia Central, Ciudad de Panamá"),
    (8.981944, -79.534444, "Farmacia La Loceria, Ciudad de Panamá"),
]

points = []
# prefer demo_coords (pre-geocoded), but try geocoding if address provided
for addr, label in places:
    pass
for lat, lon, label in demo_coords:
    points.append((lat, lon, label))
    print(f"Added demo point {label}: {lat},{lon}")

if points:
    out = create_map(points)
    print("Map written to", out)
else:
    print("No points to map; ensure geopy/folium are installed and network is available.")
