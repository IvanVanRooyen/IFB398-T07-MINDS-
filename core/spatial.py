"""Validated WGS84 inputs and spheroidal spatial predicates."""

import json
import math

from django.contrib.gis.db.models import GeometryField
from django.contrib.gis.geos import GEOSGeometry
from django.contrib.gis.measure import D
from django.db.models.functions import Cast

MAX_POSITIONS = 10_000
MAX_RADIUS_METRES = 500_000


def _finite_number(value):
    try:
        return not isinstance(value, bool) and isinstance(value, (int, float)) and math.isfinite(value)
    except OverflowError:
        return False


def _positions(coordinates):
    if not isinstance(coordinates, (list, tuple)) or not coordinates:
        raise ValueError("Geometry must contain coordinates.")
    if isinstance(coordinates[0], (list, tuple)):
        for part in coordinates:
            yield from _positions(part)
    else:
        if len(coordinates) != 2:
            raise ValueError("Use two-dimensional longitude/latitude coordinates.")
        lon, lat = coordinates
        if not all(_finite_number(v) for v in (lon, lat)):
            raise ValueError("Coordinates must be finite numbers.")
        if not (-180 <= lon <= 180 and -90 <= lat <= 90):
            raise ValueError("Coordinates must be WGS84 longitude (-180 to 180) and latitude (-90 to 90).")
        yield lon, lat


def validate_geometry(geometry, allowed_types):
    if geometry.srid != 4326:
        raise ValueError("Geometry must use WGS84 (EPSG:4326); transform projected coordinates first.")
    if geometry.geom_type not in allowed_types:
        raise ValueError("Expected geometry type: " + ", ".join(allowed_types) + ".")
    if geometry.empty:
        raise ValueError("Geometry cannot be empty.")
    for count, _ in enumerate(_positions(geometry.coords), 1):
        if count > MAX_POSITIONS:
            raise ValueError(f"Geometry exceeds the {MAX_POSITIONS:,}-position limit.")
    if not geometry.valid:
        raise ValueError("Geometry is invalid; check for crossing edges or malformed rings.")
    return geometry


def geometry_from_geojson(value, allowed_types):
    try:
        payload = json.loads(value) if isinstance(value, str) else value
        if not isinstance(payload, dict) or payload.get("type") not in allowed_types:
            raise ValueError("Expected a GeoJSON geometry of type: " + ", ".join(allowed_types) + ".")
        if "crs" in payload:
            raise ValueError("GeoJSON must use WGS84 longitude/latitude without a CRS override.")
        # Validate and bound coordinates before passing them to GEOS.
        for count, _ in enumerate(_positions(payload.get("coordinates")), 1):
            if count > MAX_POSITIONS:
                raise ValueError(f"Geometry exceeds the {MAX_POSITIONS:,}-position limit.")
        geometry = GEOSGeometry(json.dumps(payload), srid=4326)
        return validate_geometry(geometry, allowed_types)
    except (TypeError, KeyError, RecursionError) as exc:
        raise ValueError("Invalid GeoJSON coordinates.") from exc
    except ValueError:
        raise
    except Exception as exc:
        raise ValueError("Invalid GeoJSON geometry.") from exc


def search_input(body):
    if not isinstance(body, dict):
        raise ValueError("Expected a JSON object containing geometry.")
    geometry = geometry_from_geojson(body.get("geometry"), ("Point", "Polygon", "MultiPolygon"))
    radius = body.get("radius")
    if "radius" in body:
        if geometry.geom_type != "Point":
            raise ValueError("A radius requires a point geometry.")
        if (not _finite_number(radius) or not 0 < radius <= MAX_RADIUS_METRES):
            raise ValueError("Radius must be a finite number greater than zero and at most 500,000 metres.")
    return geometry, radius


def spatial_matches(queryset, field, geometry, radius=None):
    if radius is None:
        return queryset.filter(**{f"{field}__intersects": geometry})
    # Geography ST_DWithin uses metres on the WGS84 spheroid, including across
    # the antimeridian. Geometry distance on SRID 4326 would instead use degrees.
    alias = f"_search_{field}_geography"
    return queryset.alias(
        **{alias: Cast(field, GeometryField(srid=4326, geography=True))}
    ).filter(**{f"{alias}__dwithin": (geometry, D(m=radius))})
