"""OpenStreetMap helpers using geopy and folium.

Functions:
- geocode(address): return (lat, lon) or None
- reverse_geocode(lat, lon): return address string or None
- create_map(points, output_html): create an HTML map with markers

Note: geocoding uses Nominatim (OSM). Be mindful of usage policy and rate limits.
"""
from typing import List, Tuple, Optional
import json
import pathlib
from pathlib import Path
import sys

try:
    from geopy.geocoders import Nominatim
    from geopy.extra.rate_limiter import RateLimiter
    import folium
except Exception as e:
    # allow importing the module even if packages are missing; functions will raise at runtime
    Nominatim = None  # type: ignore
    RateLimiter = None  # type: ignore
    folium = None  # type: ignore


def _get_geocoder(user_agent: str = "pana_remedy_app", min_delay: float = 1.0, max_retries: int = 3, error_wait: float = 2.0, timeout: float = 10.0):
    if Nominatim is None:
        raise RuntimeError("geopy is not installed. Add geopy to requirements.txt")
    # set a reasonable timeout on requests and configure retry behaviour
    geolocator = Nominatim(user_agent=user_agent, timeout=timeout)
    return RateLimiter(geolocator.geocode, min_delay_seconds=min_delay, max_retries=max_retries, error_wait_seconds=error_wait)


# simple on-disk cache to avoid repeated geocoding requests during development
_CACHE_PATH = pathlib.Path(__file__).resolve().parent / 'cache.json'


def _load_cache() -> dict:
    try:
        if _CACHE_PATH.exists():
            return json.loads(_CACHE_PATH.read_text(encoding='utf-8'))
    except Exception:
        pass
    return {}


def _save_cache(cache: dict) -> None:
    try:
        _CACHE_PATH.write_text(json.dumps(cache, ensure_ascii=False, indent=2), encoding='utf-8')
    except Exception:
        pass


def geocode(address: str, user_agent: str = "pana_remedy_app", country_code: Optional[str] = None) -> Optional[Tuple[float, float]]:
    """Geocode an address string using OSM Nominatim. Returns (lat, lon) or None.

    If `country_code` (ISO 3166 alpha-2) is provided, Nominatim will be constrained to that country
    and the function will only return results inside that country. The function caches results
    in `cache.json` to avoid repeated queries during development.
    """
    # normalize key and check cache first
    key = address.strip().lower()
    cache = _load_cache()
    if key in cache:
        lat, lon = cache[key]
        return (lat, lon)

    try:
        geocode_fn = _get_geocoder(user_agent)
        # pass country filter to geocoder if provided
        if country_code:
            result = geocode_fn(address, country_codes=country_code)
        else:
            result = geocode_fn(address)

        if result is None:
            # if not found and no country_code was provided, try with Panama hint as helpful fallback
            if not country_code:
                try:
                    result2 = geocode_fn(f"{address}, Panama")
                    if result2:
                        lat_lon = (result2.latitude, result2.longitude)
                        try:
                            cache[key] = lat_lon
                            _save_cache(cache)
                        except Exception:
                            pass
                        return lat_lon
                except Exception:
                    pass
            return None

        # if country_code specified, ensure returned location is inside that country
        raw = getattr(result, 'raw', {})
        addrinfo = raw.get('address', {}) if isinstance(raw, dict) else {}
        country = addrinfo.get('country', '').lower()
        if country_code and country and 'panama' not in country:
            # try a second attempt forcing Panama hint
            try:
                result2 = geocode_fn(f"{address}, Panama", country_codes='pa')
                if result2:
                    lat_lon = (result2.latitude, result2.longitude)
                    try:
                        cache[key] = lat_lon
                        _save_cache(cache)
                    except Exception:
                        pass
                    return lat_lon
            except Exception:
                pass
            return None

        lat_lon = (result.latitude, result.longitude)
        try:
            cache[key] = lat_lon
            _save_cache(cache)
        except Exception:
            pass
        return lat_lon
    except Exception:
        return None


def reverse_geocode(lat: float, lon: float, user_agent: str = "pana_remedy_app") -> Optional[str]:
    """Reverse geocode coordinates to an address string. Returns None on failure."""
    if Nominatim is None:
        raise RuntimeError("geopy is not installed. Add geopy to requirements.txt")
    try:
        geolocator = Nominatim(user_agent=user_agent, timeout=10.0)
        result = geolocator.reverse((lat, lon), language="en")
        return result.address if result else None
    except Exception:
        return None


def create_map(points: List[Tuple[float, float, str]], output_html: str = "Proyecto/static/maps/map.html") -> str:
    """Create a folium map with markers.

    points: list of (lat, lon, popup_text)
    Returns the path to the saved HTML.
    """
    if folium is None:
        raise RuntimeError("folium is not installed. Add folium to requirements.txt")

    # center map on average coordinates
    lats = [p[0] for p in points]
    lons = [p[1] for p in points]
    if not points:
        # default center
        center = (0, 0)
    else:
        center = (sum(lats) / len(lats), sum(lons) / len(lons))

    m = folium.Map(location=center, zoom_start=12)
    for lat, lon, popup in points:
        folium.Marker(location=(lat, lon), popup=popup).add_to(m)

    import pathlib
    out_path = pathlib.Path(output_html)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    m.save(str(out_path))
    return str(out_path)


def fetch_pharmacies_in_country(country_name: str = "Panama", limit: int = 1000) -> List[Tuple[float, float, str]]:
    """Query Overpass API for amenity=pharmacy inside the named country. Returns list of (lat, lon, name).

    Note: may be large; `limit` caps the number of returned POIs (heuristic applied client-side).
    """
    try:
        import requests
    except Exception:
        raise RuntimeError("requests required for Overpass queries")

    # Overpass QL: find area by name, then nodes/ways/relations with amenity=pharmacy
    query = f"""
    [out:json][timeout:60];
    area["name"="{country_name}"]->.searchArea;
    (
      node["amenity"="pharmacy"](area.searchArea);
      way["amenity"="pharmacy"](area.searchArea);
      relation["amenity"="pharmacy"](area.searchArea);
    );
    out center;"""

    url = "https://overpass-api.de/api/interpreter"
    resp = requests.post(url, data={"data": query}, timeout=120)
    resp.raise_for_status()
    data = resp.json()
    elements = data.get('elements', [])
    results: List[Tuple[float, float, str]] = []
    for el in elements:
        lat = None; lon = None
        if el.get('type') == 'node':
            lat = el.get('lat'); lon = el.get('lon')
        else:
            center = el.get('center') or el.get('bounds')
            if center:
                lat = center.get('lat')
                lon = center.get('lon')
        if lat is None or lon is None:
            continue
        tags = el.get('tags') or {}
        name = tags.get('name') or tags.get('operator') or 'Farmacia'
        results.append((float(lat), float(lon), name))
        if len(results) >= limit:
            break
    return results
