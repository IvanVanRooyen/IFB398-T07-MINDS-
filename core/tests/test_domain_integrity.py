"""Normal-write and native-form guards for related records and WGS84 geometry."""
import json

from django.contrib.auth.models import User
from django.contrib.gis.geos import MultiPolygon, Point, Polygon
from django.core.exceptions import ValidationError
from django.test import TestCase
from django.urls import reverse

from core.forms import ProspectForm, SampleForm, SurveyForm, TenementForm
from core.geo_utils import projected_to_wgs84
from core.models import Drillhole, Organisation, Process, Prospect, Sample, Survey, Tenement
from core.spatial import geometry_from_geojson


class DomainIntegrityTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.org = Organisation.objects.create(name="Domain integrity")
        cls.foreign_org = Organisation.objects.create(name="Foreign domain")
        cls.project = Process.objects.create(name="North", organisation=cls.org)
        cls.other = Process.objects.create(name="South", organisation=cls.org)
        cls.foreign = Process.objects.create(name="Foreign", organisation=cls.foreign_org)
        cls.area = Polygon(((153, -27), (153.01, -27), (153.01, -26.99),
                            (153, -26.99), (153, -27)), srid=4326)
        cls.target = Prospect.objects.create(name="North target", organisation=cls.org, process=cls.project,
                                             hypothesis="Unverified", objective="Inspect", geom=Point(153, -27),
                                             area_geom=cls.area)
        cls.other_target = Prospect.objects.create(name="South target", organisation=cls.org, process=cls.other,
                                                   hypothesis="Unverified", objective="Inspect", geom=Point(153, -27))
        cls.user = User.objects.create_user("domain-author")
        cls.user.profile.organisation = cls.org
        cls.user.profile.role = "GEOLOGIST_EXPL"
        cls.user.profile.save()

    def setUp(self):
        self.client.force_login(self.user)

    def test_normal_writes_reject_cross_organisation_project(self):
        for model in [Tenement, Drillhole, Sample, Survey, Prospect]:
            values = {"name": "Mismatch", "organisation": self.org, "process": self.foreign}
            if model is Prospect:
                values.update(hypothesis="Unverified", objective="Inspect", geom=Point(153, -27))
            with self.subTest(model=model.__name__), self.assertRaises(ValidationError) as error:
                model.objects.create(**values)
            self.assertIn("process", error.exception.message_dict)
            self.assertFalse(model.objects.filter(name="Mismatch").exists())

    def test_related_prospect_must_match_project_for_normal_writes_and_forms(self):
        for model in [Drillhole, Sample, Survey]:
            with self.subTest(model=model.__name__), self.assertRaises(ValidationError) as error:
                model.objects.create(name="Mismatch", organisation=self.org, process=self.project,
                                     prospect=self.other_target)
            self.assertIn("prospect", error.exception.message_dict)
        for form_type in [SampleForm, SurveyForm]:
            form = form_type({"name": "Mismatch", "process": self.project.pk,
                              "prospect": self.other_target.pk}, organisation=self.org)
            self.assertFalse(form.is_valid())
            self.assertIn("prospect", form.errors)

    def test_native_sample_and_survey_posts_do_not_create_mismatched_records(self):
        for route, model in [("create_sample", Sample), ("create_survey", Survey)]:
            response = self.client.post(reverse(route), {"name": "Bad relationship", "process": self.project.pk,
                                                        "prospect": self.other_target.pk})
            self.assertEqual(response.status_code, 200)
            self.assertIn("prospect", response.context["form"].errors)
            self.assertFalse(model.objects.filter(name="Bad relationship").exists())

    def test_geometry_ranges_topology_srid_and_dimensions_are_validated_on_save(self):
        for point in [Point(181, 0, srid=4326), Point(0, 91, srid=4326),
                      Point(500000, 7000000, srid=28356), Point(153, -27, 5, srid=4326),
                      Point(float("inf"), -27, srid=4326)]:
            with self.subTest(point=point.wkt), self.assertRaises(ValidationError):
                Drillhole.objects.create(name="Bad coordinate", organisation=self.org,
                                         process=self.project, collar_location=point)
        invalid = Polygon(((0, 0), (1, 1), (1, 0), (0, 1), (0, 0)), srid=4326)
        with self.assertRaises(ValidationError):
            Tenement.objects.create(name="Crossed boundary", organisation=self.org, process=self.project,
                                    geom=MultiPolygon(invalid, srid=4326))

    def test_edit_forms_preserve_geometry_and_native_coordinates_until_explicitly_cleared(self):
        form = ProspectForm(instance=self.target, organisation=self.org)
        self.assertEqual(form["latitude"].value(), -27)
        self.assertEqual(form["longitude"].value(), 153)
        self.assertEqual(json.loads(form["area_geom_geojson"].value()), json.loads(self.area.geojson))
        values = {"name": self.target.name, "process": self.project.pk, "hypothesis": "Unverified",
                  "objective": "Inspect", "latitude": -27, "longitude": 153}
        unchanged = ProspectForm(values, instance=self.target, organisation=self.org)
        self.assertTrue(unchanged.is_valid(), unchanged.errors)
        unchanged.save()
        self.target.refresh_from_db()
        self.assertTrue(self.target.area_geom.equals(self.area))
        cleared = ProspectForm({**values, "area_geom_geojson": ""}, instance=self.target, organisation=self.org)
        self.assertTrue(cleared.is_valid(), cleared.errors)
        cleared.save()
        self.target.refresh_from_db()
        self.assertIsNone(self.target.area_geom)

    def test_invalid_optional_boundary_is_an_error_and_retains_saved_values(self):
        previous = self.target.area_geom.wkt
        form = ProspectForm({"name": self.target.name, "process": self.project.pk,
                             "hypothesis": "Unverified", "objective": "Inspect", "latitude": -27,
                             "longitude": 153, "area_geom_geojson": '{"type":"Polygon","coordinates":[]}'},
                            instance=self.target, organisation=self.org)
        self.assertFalse(form.is_valid())
        self.assertTrue(form.non_field_errors())
        self.target.refresh_from_db()
        self.assertEqual(self.target.area_geom.wkt, previous)

    def test_tenement_edit_prefills_preserves_and_clears_geometry(self):
        permit = Tenement.objects.create(name="Permit", organisation=self.org, process=self.project,
                                         geom=MultiPolygon(self.area, srid=4326))
        initial = TenementForm(instance=permit, organisation=self.org)
        self.assertEqual(json.loads(initial["geom_geojson"].value())["type"], "MultiPolygon")
        values = {"name": permit.name, "process": self.project.pk}
        preserve = TenementForm(values, instance=permit, organisation=self.org)
        self.assertTrue(preserve.is_valid(), preserve.errors)
        preserve.save()
        permit.refresh_from_db()
        self.assertIsNotNone(permit.geom)
        clear = TenementForm({**values, "geom_geojson": ""}, instance=permit, organisation=self.org)
        self.assertTrue(clear.is_valid(), clear.errors)
        clear.save()
        permit.refresh_from_db()
        self.assertIsNone(permit.geom)

    def test_boundary_forms_reject_wrong_geometry_type_and_crs(self):
        for form_type in [TenementForm, SurveyForm]:
            for geometry in [{"type": "Point", "coordinates": [153, -27]},
                             {"type": "Polygon", "coordinates": [[[153, -27], [154, -27], [154, -26], [153, -27]]],
                              "crs": {"type": "name", "properties": {"name": "EPSG:3857"}}}]:
                form = form_type({"name": "Bad boundary", "process": self.project.pk,
                                  "geom_geojson": json.dumps(geometry)}, organisation=self.org)
                self.assertFalse(form.is_valid())
                self.assertIn("geom_geojson", form.errors)

    def test_reparenting_cannot_leave_linked_records_in_wrong_project_or_org(self):
        Drillhole.objects.create(name="Linked collar", organisation=self.org, process=self.project, prospect=self.target)
        self.target.process = self.other
        with self.assertRaises(ValidationError):
            self.target.save()
        self.project.organisation = self.foreign_org
        with self.assertRaises(ValidationError):
            self.project.save()
        self.target.refresh_from_db()
        self.project.refresh_from_db()
        self.assertEqual(self.target.process_id, self.project.pk)
        self.assertEqual(self.project.organisation_id, self.org.pk)

    def test_coordinate_transform_has_known_central_meridian_and_hemisphere(self):
        for zone, expected in [(54, 141), (55, 147), (56, 153)]:
            lon, lat = projected_to_wgs84(500000, 7000000, 28300 + zone)
            self.assertAlmostEqual(lon, expected, places=7)
            self.assertAlmostEqual(lat, -27.12246964, places=6)
        with self.assertRaises(ValueError):
            projected_to_wgs84(7000000, 500000, 28356)

    def test_geojson_limit_and_numeric_extremes_are_rejected(self):
        for coordinates in [[10**400, 0], [True, 0]]:
            with self.assertRaises(ValueError):
                geometry_from_geojson({"type": "Point", "coordinates": coordinates}, ("Point",))
        with self.assertRaises(ValueError):
            geometry_from_geojson({"type": "Polygon", "coordinates": [[[0, 0]] * 10001]}, ("Polygon",))

    def test_numeric_and_date_ranges_are_validated_without_rejecting_unmapped_holes(self):
        from datetime import date
        for values in [{"depth": -1}, {"depth": float("nan")}, {"dip": -91}, {"azimuth": 361},
                       {"date_commenced": date(2026, 2, 2), "date_completed": date(2026, 2, 1)}]:
            with self.subTest(values=values), self.assertRaises(ValidationError):
                Drillhole.objects.create(name="Invalid collar", organisation=self.org, process=self.project, **values)
        hole = Drillhole.objects.create(name="Valid unmapped", organisation=self.org, process=self.project,
                                       depth=0, dip=-90, azimuth=360)
        self.assertIsNone(hole.collar_location)

    def test_project_boundary_native_prefill_clear_and_invalid_save_preservation(self):
        self.project.geom = MultiPolygon(self.area, srid=4326)
        self.project.save()
        url = reverse("edit_process_geometry", args=[self.project.pk])
        response = self.client.get(url)
        self.assertContains(response, 'id="id_geom_geojson" value="{')
        self.client.post(url, {"geom_geojson": self.area.geojson})
        self.project.refresh_from_db()
        self.assertTrue(self.project.geom[0].equals(self.area))
        self.client.post(url, {"geom_geojson": '{"type":"Point","coordinates":[153,-27]}'})
        self.project.refresh_from_db()
        self.assertTrue(self.project.geom[0].equals(self.area))
        response = self.client.post(url, {"geom_geojson": ""})
        self.assertEqual(response.status_code, 302)
        self.project.refresh_from_db()
        self.assertIsNone(self.project.geom)
