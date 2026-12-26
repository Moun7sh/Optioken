"""Renders the HTML pages and emails in templates/."""

import hashlib
from base64 import b64encode
from pathlib import Path

from jinja2 import Environment, FileSystemLoader

from optioken.catalogue import CHECKED, MODELS, PROVIDERS
from optioken.report import less, long_date, money, price
from optioken.settings import settings

TEMPLATES = Path(__file__).parent.parent / "templates"

# This script sets the colour theme before the first paint, so it has to be inline.
_theme = (TEMPLATES / "theme.js").read_text("utf-8").strip()
_theme_hash = b64encode(hashlib.sha256(_theme.encode()).digest()).decode()

# Browsers may only run our own scripts and the one above, whatever ends up in a page.
CONTENT_POLICY = "; ".join(
    [
        "default-src 'none'",
        f"script-src 'self' 'sha256-{_theme_hash}'",
        "style-src 'self'",
        "img-src 'self' data:",
        "connect-src 'self'",
        "form-action 'self'",
        "base-uri 'none'",
        "frame-ancestors 'none'",
    ]
)

# Any website may show this one page in a frame. It has no scripts and no forms.
EMBED_POLICY = "; ".join(
    [
        "default-src 'none'",
        "style-src 'self'",
        "form-action 'none'",
        "base-uri 'none'",
        "frame-ancestors *",
    ]
)

_env = Environment(
    loader=FileSystemLoader(TEMPLATES),
    autoescape=True,
    trim_blocks=True,
    lstrip_blocks=True,
)
_env.filters |= {
    "money": money,
    "less": less,
    "price": price,
    "long_date": long_date,
    "count": lambda number: f"{number:,.10g}",
}
_env.globals |= {
    "theme": _theme,
    "models": MODELS.values(),
    "providers": PROVIDERS,
    "checked": CHECKED,
}


def render(template: str, **values: object) -> str:
    return _env.get_template(template).render(origin=settings().origin, **values)
