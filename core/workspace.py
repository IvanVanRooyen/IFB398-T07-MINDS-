"""Project context and navigation shared by the server-rendered workspace."""

from uuid import UUID

from django.db.models import Subquery
from django.http import Http404
from django.shortcuts import get_object_or_404

from .access import AUTHOR_ROLES, organisation_filter
from .models import Process


def selected_project(request):
    if hasattr(request, "workspace_project"):
        return request.workspace_project
    value = request.GET.get("project", "").strip()
    project = None
    if value:
        try:
            project_id = UUID(value)
        except (ValueError, TypeError):
            raise Http404("Project not found")
        project = get_object_or_404(
            Process.objects.filter(organisation_filter(request.user)), pk=project_id
        )
    request.workspace_project = project
    return project


def bind_project(request, project):
    explicit = selected_project(request)
    if explicit and project and explicit.pk != project.pk:
        raise Http404("This record belongs to a different project")
    request.workspace_project = project


def project_scope(request, queryset, field="process"):
    project = selected_project(request)
    return queryset.filter(**{field: project.pk}) if project else queryset


def report_series(queryset):
    latest = queryset.order_by("series_id", "-version_number", "-created_at").distinct("series_id")
    return queryset.filter(pk__in=Subquery(latest.values("pk")))


def workspace_context(request):
    if not request.user.is_authenticated:
        return {}
    profile = getattr(request.user, "profile", None)
    role = getattr(profile, "role", "")
    superuser = request.user.is_superuser
    review = superuser or role in {"ADMIN", "DATA_MANAGER", "OPS_MANAGER"} or bool(
        profile and (profile.can_approve_jorc or profile.can_approve_valmin)
    )
    name = getattr(getattr(request, "resolver_match", None), "url_name", "") or ""
    if name in {"dashboard", "home"}:
        section, landing = "overview", "dashboard"
    elif name in {"projects", "create_project", "project_detail", "edit_process_geometry"}:
        section, landing = "projects", "projects"
    elif name in {"map_view", "prospects", "prospect_detail", "create_prospect", "edit_prospect"}:
        section, landing = "investigation", "map_view"
    elif "report" in name or name == "approval_workflows_list":
        section, landing = "reports", "report_list"
    elif name == "audit_log":
        section, landing = "administration", "audit_log"
    else:
        section, landing = "data", "documents"
    return {"workspace": {
        "section": section, "landing": landing, "route": name,
        "project": selected_project(request),
        "projects": Process.objects.filter(organisation_filter(request.user)).order_by("name"),
        "organisation": getattr(profile, "organisation", None),
        "can_author": superuser or (bool(getattr(profile, "organisation_id", None)) and role in AUTHOR_ROLES),
        "can_upload": superuser or (bool(getattr(profile, "organisation_id", None)) and role in set(AUTHOR_ROLES) - {"COMPETENT_PERSON"}),
        "can_import": superuser or role in {"ADMIN", "DATA_MANAGER"},
        "can_field": superuser or role in {"GEOLOGIST_EXPL", "FIELD_LEAD", "DATA_MANAGER", "ADMIN"},
        "can_compose": superuser or (bool(getattr(profile, "organisation_id", None)) and role in set(AUTHOR_ROLES) - {"COMPETENT_PERSON"}),
        "can_review": review,
        "can_audit": superuser or role in {"ADMIN", "DATA_MANAGER", "OPS_MANAGER"},
        "can_admin": request.user.is_staff,
    }}
