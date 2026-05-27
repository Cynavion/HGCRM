"""Inline Lucide SVG icons in templates.

Usage:
    {% load icons %}
    {% icon "house" "h-6 w-6 text-gray-200 hover:text-amber-500" title="Startseite" %}

The SVG is inlined (not <img>) so the icon inherits Tailwind text-* / hover:
colors via `stroke="currentColor"`. Lucide's fixed width/height attributes are
stripped so sizing comes entirely from the classes you pass.

Icons are read from static/icons/, which `npm run sync-icons` populates from
node_modules/lucide-static based on the names referenced across templates.
"""
import re
from functools import lru_cache
from pathlib import Path

from django import template
from django.conf import settings
from django.utils.html import escape
from django.utils.safestring import mark_safe

register = template.Library()

ICON_DIR = Path(settings.BASE_DIR) / 'static' / 'icons'

_COMMENT_RE = re.compile(r'<!--.*?-->', re.DOTALL)
_SIZE_RE = re.compile(r'\s+(?:width|height)="[^"]*"')
_CLASS_RE = re.compile(r'\bclass="[^"]*"')
_OPEN_TAG_RE = re.compile(r'<svg\b[^>]*>', re.DOTALL)
_WS_RE = re.compile(r'\s*\n\s*')


@lru_cache(maxsize=512)
def _load_raw(name):
    path = ICON_DIR / f'{name}.svg'
    if not path.exists():
        return None
    return path.read_text(encoding='utf-8')


@register.simple_tag
def icon(name, classes='', title=''):
    raw = _load_raw(name)
    if raw is None:
        # Make missing/mistyped icons obvious in development, silent in prod.
        if settings.DEBUG:
            return mark_safe(
                f'<span class="inline-flex items-center border border-dashed '
                f'border-red-500 text-red-500 text-[10px] px-1">{escape(name)}?</span>'
            )
        return ''

    svg = _COMMENT_RE.sub('', raw).strip()

    # Rewrite ONLY the root <svg> opening tag: drop its fixed width/height (so
    # sizing comes from classes), set the class, and add an optional title.
    # Inner elements (e.g. a <rect> frame) keep their own width/height.
    match = _OPEN_TAG_RE.search(svg)
    open_tag = _SIZE_RE.sub('', match.group(0))
    cls = escape(classes)
    if _CLASS_RE.search(open_tag):
        open_tag = _CLASS_RE.sub(f'class="{cls}"', open_tag, count=1)
    else:
        open_tag = open_tag.replace('<svg', f'<svg class="{cls}"', 1)
    if title:
        open_tag = f'{open_tag}<title>{escape(title)}</title>'
    svg = svg[:match.start()] + open_tag + svg[match.end():]

    svg = _WS_RE.sub(' ', svg).strip()
    svg = re.sub(r'\s+(/?>)', r'\1', svg)  # tidy stray space before > left by stripped attrs
    return mark_safe(svg)
