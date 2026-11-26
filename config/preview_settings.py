"""Temporary private HTTPS preview behind the host's Cloudflare Tunnel."""

import os
import re

from django.core.exceptions import ImproperlyConfigured

os.environ.setdefault("DOCUMENT_STORAGE", "filesystem")

from .settings import *  # noqa: E402,F403

hostname = os.environ.get("PREVIEW_HOSTNAME", "").strip().lower()
if len(hostname) > 253 or not re.fullmatch(
    r"(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z]{2,63}", hostname
):
    raise ImproperlyConfigured(
        "PREVIEW_HOSTNAME must be a DNS hostname without a scheme, port or wildcard."
    )

DEBUG = False
ALLOWED_HOSTS = [hostname]
CSRF_TRUSTED_ORIGINS = [f"https://{hostname}"]
# The origin is loopback-only; Cloudflare supplies the external request scheme.
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
SECURE_SSL_REDIRECT = True
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
ALLOW_DEMO_SEED = False
