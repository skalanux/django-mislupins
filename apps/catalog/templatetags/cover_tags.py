from django import template
from django.templatetags.static import static

register = template.Library()


@register.simple_tag
def issue_cover_url(issue):
    """URL de la tapa, con fallback si falta en el manifest de staticfiles."""
    try:
        return static(issue.cover_static)
    except ValueError:
        return static("img/sintapa.gif")
