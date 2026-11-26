"""HTTPS/proxy/CSRF behavior of the private-preview settings profile."""

import importlib
import os
from unittest.mock import patch

from django.contrib.auth.models import User
from django.test import Client, TestCase, override_settings


class PreviewSettingsTests(TestCase):
    def setUp(self):
        with patch.dict(os.environ, {"PREVIEW_HOSTNAME": "preview.example.test"}):
            profile = importlib.import_module("config.preview_settings")
            profile = importlib.reload(profile)
        self.enterContext(
            override_settings(
                **{
                    name: getattr(profile, name)
                    for name in (
                        "DEBUG",
                        "ALLOWED_HOSTS",
                        "CSRF_TRUSTED_ORIGINS",
                        "SECURE_PROXY_SSL_HEADER",
                        "SECURE_SSL_REDIRECT",
                        "SESSION_COOKIE_SECURE",
                        "CSRF_COOKIE_SECURE",
                        "ALLOW_DEMO_SEED",
                    )
                }
            )
        )
        self.client = Client(
            enforce_csrf_checks=True,
            HTTP_HOST="preview.example.test",
            HTTP_X_FORWARDED_PROTO="https",
        )

    def test_forwarded_https_login_has_secure_csrf_cookie(self):
        response = self.client.get("/auth/login/")
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.cookies["csrftoken"]["secure"])

    def test_map_requests_can_identify_origin_without_disclosing_record_urls(self):
        response = self.client.get("/auth/login/")
        self.assertEqual(response.headers["Referrer-Policy"], "strict-origin-when-cross-origin")

    def test_posted_login_from_preview_origin_passes_csrf_and_sets_secure_session(self):
        User.objects.create_user("private-preview-user", password="test-password-only")
        self.client.get("/auth/login/")
        response = self.client.post(
            "/auth/login/",
            {
                "username": "private-preview-user",
                "password": "test-password-only",
                "csrfmiddlewaretoken": self.client.cookies["csrftoken"].value,
            },
            HTTP_ORIGIN="https://preview.example.test",
        )
        self.assertEqual(response.status_code, 302)
        self.assertTrue(response.cookies["sessionid"]["secure"])

    def test_untrusted_origin_is_rejected(self):
        self.client.get("/auth/login/")
        response = self.client.post(
            "/auth/login/",
            {"csrfmiddlewaretoken": self.client.cookies["csrftoken"].value},
            HTTP_ORIGIN="https://other.example.test",
        )
        self.assertEqual(response.status_code, 403)

    def test_untrusted_host_is_rejected_without_debug_details(self):
        response = self.client.get("/auth/login/", HTTP_HOST="other.example.test")
        self.assertEqual(response.status_code, 400)
        self.assertNotContains(response, "Traceback", status_code=400)

    def test_plain_origin_request_redirects_to_https(self):
        response = self.client.get("/auth/login/", HTTP_X_FORWARDED_PROTO="http")
        self.assertEqual(response.status_code, 301)
        self.assertEqual(response["Location"], "https://preview.example.test/auth/login/")

    def test_application_still_requires_its_own_login(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 302)
        self.assertIn("/auth/login/", response["Location"])
