"""Proyecto.geolocation package
Provides simple OSM-based geocoding and map creation utilities.
"""

from .osm_geo import geocode, reverse_geocode, create_map, fetch_pharmacies_in_country

__all__ = ["geocode", "reverse_geocode", "create_map", "fetch_pharmacies_in_country"]
