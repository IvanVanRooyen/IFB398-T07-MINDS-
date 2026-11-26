from urllib.parse import urlencode

from django import template
from django.urls import reverse

from core.workspace import selected_project

register = template.Library()


@register.simple_tag(takes_context=True)
def workspace_url(context, name, *args, **kwargs):
    url = reverse(name, args=args, kwargs=kwargs)
    project = selected_project(context["request"])
    return f"{url}?{urlencode({'project': project.pk})}" if project else url


@register.simple_tag(takes_context=True)
def query_url(context, **changes):
    query = context["request"].GET.copy()
    for key, value in changes.items():
        if value is None:
            query.pop(key, None)
        else:
            query[key] = value
    return "?" + query.urlencode()
