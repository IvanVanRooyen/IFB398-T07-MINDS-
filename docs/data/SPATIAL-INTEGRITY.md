# Spatial and related-record integrity

The workspace stores map geometry as two-dimensional WGS84 longitude/latitude (EPSG:4326). Project and tenement boundaries are multipolygons, prospect locations and drillhole collars are points, and prospect/survey coverage areas are polygons. Optional missing geometry remains distinct from a recorded location; an unmapped collar is a valid record.

## Search behaviour

Radius searches submit a point and a numeric radius in metres. PostgreSQL/PostGIS evaluates `ST_DWithin` after casting each stored geometry to geography, using the WGS84 spheroid. This measures the shortest surface distance to the feature, including a polygon's boundary, rather than its centroid. It avoids converting metres into degrees or using Web Mercator distances. The radius must be finite, greater than zero and at most 500,000 metres; the interface accepts 0.1–500 kilometres.

The map's circle is a 64-segment spherical preview. It does not determine membership in the result set. Drawn polygon searches use geometric intersection, including boundary contact. Prospect searches consider both their location and optional area. Search results and evidence retain organisation, project and document-clearance restrictions. Evidence includes current documents associated directly with matched projects/tenements or through explicit record links. Lists show at most twenty items per type and link to their detail pages.

The endpoint accepts Point, Polygon and MultiPolygon geometry objects. Invalid topology, empty geometry, non-finite or out-of-range coordinates, boolean/string coordinates, unsupported dimensions, CRS overrides, excessive geometry and invalid radii return HTTP 400. The application currently limits each submitted/stored geometry to 10,000 positions. Polygon requests cannot also specify a radius.

## Write boundaries

Ordinary `save()` and form writes for projects, prospects, tenements, drillholes, samples and field surveys validate geometry and related records. A record's project must belong to its organisation. An optional prospect must belong to that same project and organisation. A prospect with linked drillholes/samples/surveys cannot be moved to another project, and a project containing records cannot be moved to another organisation.

Depth must be finite and non-negative; collar dip is within -90 to 90 degrees and azimuth within 0 to 360 degrees. Survey and drilling end dates cannot precede their start dates. These guards do not reinterpret negative assay results: below-detection notation remains supported by the existing import/reporting pipeline.

Geometry edit forms initialise native coordinate and boundary inputs from saved values. Omitting an optional boundary preserves it; explicitly submitting an empty boundary clears it. Malformed optional boundaries produce validation feedback rather than silently keeping or discarding a value. Project boundary saving and its audit entry share a database transaction.

These are application validation boundaries, not cross-table database constraints. `QuerySet.update()`, bulk operations, raw SQL and concurrent reparenting outside the supported workflows can bypass them. Legacy/inconsistent records still need auditing, and exports retain their independent defensive checks. Existing data is not automatically rewritten or repaired.

## Coordinate reference systems

Workbook ingestion retains raw easting/northing and the parsed source EPSG code, and transforms to WGS84 with explicit X/Y axis order. The existing GRID parser supports MGA94 and AMG84 zones 54–56. Unsupported/missing grids with supplied coordinates and incomplete coordinate pairs are rejected. Geographic coordinates must not be relabelled as projected coordinates or vice versa.

Regression fixtures verify the MGA94 central meridians in three zones, the southern hemisphere, reversed input rejection, search membership in four bearings at four latitudes, date-line radius searches and minimum distance to polygon edges. These checks establish the implemented transformations and query semantics; they are not a survey-accuracy certification.

## Verification and remaining limits

Nineteen database/HTTP/form regressions replace three mock tests that pinned the old degree-buffer implementation. Browser checks exercise the actual radius payload, invalid-radius feedback, linked results with project context, and native prospect/project boundary edits. All write checks use isolated synthetic data.

Large-catalogue performance remains to benchmark: geography casts currently have no dedicated expression index. Polygons crossing the antimeridian should be split before submission; automatic polygon cutting is not implemented. Complete geological interval/overlap policies, concurrent reparenting guarantees and database-wide enforcement remain separate work.

References: [PostGIS ST_DWithin](https://postgis.net/docs/ST_DWithin.html), [GeoDjango distance lookups](https://docs.djangoproject.com/en/5.2/ref/contrib/gis/geoquerysets/#distance-lookups), [GeoJSON coordinate system](https://www.rfc-editor.org/rfc/rfc7946#section-4).
