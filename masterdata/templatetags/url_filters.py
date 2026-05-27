from django import template

register = template.Library()


@register.filter
def path_startswith(path, prefix):
    return path.startswith(prefix)
