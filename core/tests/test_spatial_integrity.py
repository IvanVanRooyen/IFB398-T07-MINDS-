"""Real PostGIS regressions for WGS84 search distances and geometry inputs."""
import json

from django.contrib.auth.models import User
from django.contrib.gis.geos import MultiPolygon, Point, Polygon
from django.test import TestCase
from django.urls import reverse
from pyproj import Geod

from core.models import Drillhole, Organisation, Process, Prospect, Tenement


class SpatialSearchIntegrityTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.org = Organisation.objects.create(name="Spatial integrity")
        cls.other_org = Organisation.objects.create(name="Spatial hidden")
        cls.project = Process.objects.create(name="Distance project", organisation=cls.org)
        cls.second = Process.objects.create(name="Other project", organisation=cls.org)
        cls.foreign = Process.objects.create(name="Hidden project", organisation=cls.other_org)
        cls.user = User.objects.create_user("spatial-author")
        cls.user.profile.organisation = cls.org
        cls.user.profile.role = "GEOLOGIST_EXPL"
        cls.user.profile.save()

    def setUp(self):
        self.client.force_login(self.user)

    def search(self, geometry, radius=None, **query):
        body = {"geometry": geometry}
        if radius is not None:
            body["radius"] = radius
        url = reverse("spatial_search")
        if query:
            from urllib.parse import urlencode
            url += "?" + urlencode(query)
        return self.client.post(url, json.dumps(body), content_type="application/json")

    def hole(self, name, lon, lat, project=None):
        project = project or self.project
        return Drillhole.objects.create(name=name, organisation=project.organisation,
                                        process=project, collar_location=Point(lon, lat, srid=4326))

    def test_radius_uses_metres_in_all_directions_and_at_different_latitudes(self):
        geod = Geod(ellps="WGS84")
        for lat in [0, -27, -60, 80]:
            for bearing in [0, 90, 180, 270]:
                with self.subTest(latitude=lat, bearing=bearing):
                    lon_in, lat_in, _ = geod.fwd(153, lat, bearing, 990)
                    lon_out, lat_out, _ = geod.fwd(153, lat, bearing, 1010)
                    inside = self.hole("Inside", lon_in, lat_in)
                    outside = self.hole("Outside", lon_out, lat_out)
                    response = self.search({"type": "Point", "coordinates": [153, lat]}, 1000)
                    self.assertEqual(response.status_code, 200)
                    self.assertIn(inside.pk, [r["id"] for r in response.context["drillholes"]])
                    self.assertNotIn(outside.pk, [r["id"] for r in response.context["drillholes"]])
                    inside.delete()
                    outside.delete()

    def test_radius_crosses_antimeridian(self):
        inside = self.hole("Across dateline", -179.999, 0)
        self.hole("Outside dateline", -179.98, 0)
        response = self.search({"type": "Point", "coordinates": [179.999, 0]}, 500)
        self.assertEqual([r["id"] for r in response.context["drillholes"]], [inside.pk])

    def test_radius_matches_nearest_boundary_not_centroid_for_all_geometry_types(self):
        area = Polygon(((153.005, -27.01), (153.1, -27.01), (153.1, -26.99),
                        (153.005, -26.99), (153.005, -27.01)), srid=4326)
        self.project.geom = MultiPolygon(area, srid=4326)
        self.project.save()
        permit = Tenement.objects.create(name="Edge permit", organisation=self.org,
                                         process=self.project, geom=MultiPolygon(area, srid=4326))
        target = Prospect.objects.create(name="Area target", organisation=self.org, process=self.project,
                                         hypothesis="Unverified", objective="Inspect", geom=Point(154, -27),
                                         area_geom=area)
        response = self.search({"type": "Point", "coordinates": [153, -27]}, 600)
        self.assertEqual([r["id"] for r in response.context["processes"]], [self.project.pk])
        self.assertEqual([r["id"] for r in response.context["tenements"]], [permit.pk])
        self.assertEqual([r["id"] for r in response.context["prospects"]], [target.pk])

    def test_polygon_includes_boundary_points_and_keeps_project_and_org_scope(self):
        inside = self.hole("Scoped boundary", 153, -27)
        self.hole("Other project", 153, -27, self.second)
        self.hole("Hidden organisation", 153, -27, self.foreign)
        response = self.search({"type": "Polygon", "coordinates": [
            [[153, -27], [153.01, -27], [153.01, -26.99], [153, -26.99], [153, -27]]
        ]}, project=self.project.pk)
        self.assertEqual([r["id"] for r in response.context["drillholes"]], [inside.pk])
        radius = self.search({"type": "Point", "coordinates": [153, -27]}, 1000, project=self.project.pk)
        self.assertEqual([r["id"] for r in radius.context["drillholes"]], [inside.pk])

    def test_invalid_geometry_and_radius_return_400_without_query_failures(self):
        bodies = [None, [], {}, {"geometry": None},
                  {"geometry": {"type": "Point", "coordinates": [181, 0]}},
                  {"geometry": {"type": "Point", "coordinates": [0, -91]}},
                  {"geometry": {"type": "Point", "coordinates": [True, 0]}},
                  {"geometry": {"type": "Point", "coordinates": [0, float("nan")]}},
                  {"geometry": {"type": "Point", "coordinates": [0, 0, 12]}},
                  {"geometry": {"type": "Point", "coordinates": []}},
                  {"geometry": {"type": "GeometryCollection", "geometries": []}},
                  {"geometry": {"type": "Point", "coordinates": [0, 0], "crs": {}}},
                  {"geometry": {"type": "Polygon", "coordinates": [
                      [[0, 0], [1, 1], [1, 0], [0, 1], [0, 0]]]}}]
        for radius in [0, -1, True, "1000", None, float("inf"), 500001]:
            bodies.append({"geometry": {"type": "Point", "coordinates": [0, 0]}, "radius": radius})
        bodies.append({"geometry": {"type": "Polygon", "coordinates": [
            [[0, 0], [1, 0], [1, 1], [0, 0]]]}, "radius": 1000})
        for body in bodies:
            with self.subTest(body=body):
                response = self.client.post(reverse("spatial_search"), json.dumps(body), content_type="application/json")
                self.assertEqual(response.status_code, 400)

    def test_spatial_documents_include_direct_permit_evidence_with_clearance_and_scope(self):
        from core.models import Document
        area = Polygon(((153, -27), (153.01, -27), (153.01, -26.99), (153, -27)), srid=4326)
        permit = Tenement.objects.create(name="Evidence permit", organisation=self.org, process=self.project,
                                         geom=MultiPolygon(area, srid=4326))
        doc = Document.objects.create(title="Permit source", organisation=self.org, process=self.project,
                                      tenement=permit, file="", confidentiality="internal", checksum_sha256="1" * 64)
        Document.objects.create(title="Restricted source", organisation=self.org, process=self.project,
                                tenement=permit, file="", confidentiality="jorc_restricted", checksum_sha256="2" * 64)
        response = self.search({"type": "Point", "coordinates": [153.005, -26.999]}, 100,
                               project=self.project.pk)
        self.assertEqual([d["id"] for d in response.context["documents"]], [doc.pk])
