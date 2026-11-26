"""HTTP regressions for project navigation, capabilities and report identity."""
from django.contrib.auth.models import User
from django.contrib.gis.geos import Point
from django.core.cache import cache
from django.test import TestCase
from django.urls import reverse

from core.models import Document, Drillhole, Organisation, Process, Prospect, SavedReport


class WorkspaceTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.org = Organisation.objects.create(name="Workspace organisation")
        cls.other_org = Organisation.objects.create(name="Hidden organisation")
        cls.project = Process.objects.create(name="North project", organisation=cls.org)
        cls.second = Process.objects.create(name="South project", organisation=cls.org)
        cls.foreign = Process.objects.create(name="Hidden project", organisation=cls.other_org)
        cls.author = cls.person("workspace-author", "GEOLOGIST_EXPL")
        cls.viewer = cls.person("workspace-viewer", "VIEWER")
        cls.manager = cls.person("workspace-manager", "DATA_MANAGER")
        cls.reviewer = cls.person("workspace-reviewer", "COMPETENT_PERSON")
        cls.reviewer.profile.can_approve_jorc = True
        cls.reviewer.profile.save()
        cls.hole = Drillhole.objects.create(name="N-01", organisation=cls.org, process=cls.project, collar_location=Point(153, -27))
        cls.unmapped = Drillhole.objects.create(name="N-02", organisation=cls.org, process=cls.project)
        cls.other_hole = Drillhole.objects.create(name="S-01", organisation=cls.org, process=cls.second)
        cls.prospect = Prospect.objects.create(name="North target", process=cls.project, organisation=cls.org, hypothesis="Unverified", objective="Investigate", geom=Point(153, -27))
        cls.doc = Document.objects.create(title="North evidence", process=cls.project, organisation=cls.org, file="", confidentiality="internal", checksum_sha256="c" * 64)
        cls.second_doc = Document.objects.create(title="South evidence", process=cls.second, organisation=cls.org, file="", confidentiality="internal", checksum_sha256="d" * 64)
        cls.old = SavedReport.objects.create(title="Previous title", process=cls.project, organisation=cls.org, content_md="v1", created_by=cls.author)
        cls.current = SavedReport.objects.create(title="Current title", process=cls.project, organisation=cls.org, content_md="v2", created_by=cls.author, series_id=cls.old.series_id, version_number=2, parent_version=cls.old)

    @classmethod
    def person(cls, username, role):
        user = User.objects.create_user(username=username)
        user.profile.organisation = cls.org
        user.profile.role = role
        user.profile.clearance_level = "CONFIDENTIAL"
        user.profile.save()
        return user

    def setUp(self):
        cache.clear()
        self.client.force_login(self.author)

    def test_scope_filters_register_and_unmapped_filter_together(self):
        response = self.client.get(reverse("drillholes"), {"project": self.project.pk, "position": "unmapped"})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(list(response.context["page"]), [self.unmapped])
        self.assertEqual(response.context["workspace"]["project"], self.project)

    def test_all_projects_is_an_explicit_scope_exit(self):
        scoped = self.client.get(reverse("drillholes"), {"project": self.project.pk})
        self.assertEqual(scoped.context["page"].paginator.count, 2)
        unscoped = self.client.get(reverse("drillholes"), {"project": ""})
        self.assertEqual(unscoped.context["page"].paginator.count, 3)
        self.assertIsNone(unscoped.context["workspace"]["project"])

    def test_scoped_map_and_geojson_agree_and_keep_unmapped_records(self):
        page = self.client.get(reverse("map_view"), {"project": self.project.pk})
        self.assertEqual(page.context["map_holes_total"], 2)
        self.assertEqual(page.context["map_unmapped"], 1)
        data = self.client.get(reverse("geojson_drillholes"), {"project": self.project.pk}).json()
        self.assertEqual([f["properties"]["name"] for f in data["features"]], ["N-01"])

    def test_map_cannot_select_a_record_outside_project(self):
        self.assertEqual(self.client.get(reverse("map_view"), {"project": self.project.pk, "record": self.other_hole.pk}).status_code, 404)

    def test_invalid_or_foreign_project_never_broadens_results(self):
        for project in ["not-a-uuid", str(self.foreign.pk)]:
            for route in ["documents", "drillholes", "map_view", "geojson_drillholes", "report_list", "create_prospect"]:
                with self.subTest(route=route, project=project):
                    self.assertEqual(self.client.get(reverse(route), {"project": project}).status_code, 404)

    def test_cached_library_does_not_leak_other_project_into_scoped_results(self):
        self.client.get(reverse("documents"))
        response = self.client.get(reverse("documents"), {"project": self.project.pk})
        self.assertEqual(list(response.context["page"].object_list), [self.doc])

    def test_report_library_lists_latest_revision_once(self):
        response = self.client.get(reverse("report_list"), {"project": self.project.pk})
        self.assertTemplateUsed(response, "core/report_library.html")
        self.assertEqual(list(response.context["reports_page"]), [self.current])
        self.assertNotContains(response, "Previous title")

    def test_report_setup_retains_project_and_offers_manual_default(self):
        response = self.client.get(reverse("report_compose"), {"project": self.project.pk})
        self.assertEqual(response.context["composition_form"]["process_id"].value(), self.project.pk)
        self.assertEqual(response.context["composition_form"]["drafting_mode"].value(), "manual")

    def test_record_detail_establishes_project_context_without_query_string(self):
        response = self.client.get(reverse("drillhole_detail", args=[self.hole.pk]))
        self.assertEqual(response.context["workspace"]["project"], self.project)
        self.assertContains(response, f'/documents/?project={self.project.pk}')

    def test_author_project_creation_assigns_own_organisation(self):
        response = self.client.post(reverse("create_project"), {"name": "New project", "mode": "PROJECT", "organisation": self.other_org.pk, "commodity": "Copper"})
        project = Process.objects.get(name="New project")
        self.assertRedirects(response, reverse("project_detail", args=[project.pk]))
        self.assertEqual(project.organisation, self.org)

    def test_viewer_sees_records_but_not_author_import_or_admin_actions(self):
        self.client.force_login(self.viewer)
        response = self.client.get(reverse("drillholes"))
        self.assertContains(response, "N-01")
        self.assertNotContains(response, 'href="/drillholes/import/')
        self.assertNotContains(response, "Platform administration")
        self.assertEqual(self.client.get(reverse("create_project")).status_code, 403)
        self.assertEqual(self.client.get(reverse("report_compose")).status_code, 403)

    def test_manager_and_reviewer_can_find_permitted_work_without_platform_admin(self):
        self.client.force_login(self.manager)
        self.assertContains(self.client.get(reverse("drillholes")), 'href="/drillholes/import/')
        self.client.force_login(self.reviewer)
        response = self.client.get(reverse("report_list"))
        self.assertContains(response, 'href="/ai/approvals/')
        self.assertNotContains(response, "Platform administration")

    def test_overview_counts_are_scoped_and_report_versions_are_not_double_counted(self):
        response = self.client.get(reverse("dashboard"), {"project": self.project.pk})
        self.assertEqual(response.context["metrics"]["drillhole_count"], 2)
        self.assertEqual(response.context["metrics"]["document_count"], 1)
        self.assertEqual(response.context["draft_count"], 1)
        self.assertEqual(response.context["unmapped_count"], 1)

    def test_prospect_form_prefills_the_accessible_project(self):
        response = self.client.get(reverse("create_prospect"), {"project": self.project.pk})
        self.assertEqual(response.context["form"]["process"].value(), self.project.pk)

    def test_out_of_range_prospect_coordinates_do_not_create_a_record(self):
        response = self.client.post(reverse("create_prospect"), {
            "name": "Invalid location", "process": self.project.pk,
            "hypothesis": "Unverified", "objective": "Investigate", "latitude": "91", "longitude": "153",
        })
        self.assertIn("latitude", response.context["form"].errors)
        self.assertFalse(Prospect.objects.filter(name="Invalid location").exists())

    def test_project_directory_counts_current_documents_only(self):
        Document.objects.create(title="Historic evidence", organisation=self.org, process=self.project,
                                file="", checksum_sha256="e" * 64, is_latest=False)
        response = self.client.get(reverse("projects"), {"q": "North"})
        self.assertEqual(response.context["page"][0].document_count, 1)

    def test_map_evidence_follows_selected_record_project_in_all_projects_view(self):
        response = self.client.get(reverse("map_view"), {"record": self.hole.pk})
        self.assertEqual(list(response.context["map_documents"]), [self.doc])
        self.assertEqual(list(response.context["map_reports"]), [self.current])

    def test_field_forms_prefill_scope_without_replacing_bound_values(self):
        for route in ["create_sample", "create_survey"]:
            with self.subTest(route=route):
                url = reverse(route) + f"?project={self.project.pk}"
                response = self.client.get(url)
                self.assertEqual(response.context["form"]["process"].value(), self.project.pk)
                invalid = self.client.post(url, {"process": self.second.pk})
                self.assertIn("name", invalid.context["form"].errors)
                self.assertEqual(invalid.context["form"]["process"].value(), str(self.second.pk))

    def test_report_content_search_keeps_scope_and_latest_revision(self):
        self.current.content_md = "Recorded tourmaline in the sampled interval."
        self.current.save()
        self.old.content_md = "Historic garnet observation."
        self.old.save()
        SavedReport.objects.create(title="Other project report", process=self.second, organisation=self.org,
                                   content_md="Recorded tourmaline.", created_by=self.author)
        response = self.client.get(reverse("report_list"), {"project": self.project.pk, "q": "tourmaline"})
        self.assertEqual(list(response.context["reports_page"]), [self.current])
        historic = self.client.get(reverse("report_list"), {"project": self.project.pk, "q": "garnet"})
        self.assertEqual(historic.context["reports_page"].paginator.count, 0)
