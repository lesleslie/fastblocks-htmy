"""FastBlocks adapter — wire fastblocks-ui assets and helpers into a FastBlocks app.

FastBlocks templates use ACB's ``[[ ... ]]`` delimiters (not Jinja's ``{{ ... }}``).
This adapter exposes:

- the on-disk paths of the shipped ``fastblocks-ui`` CSS/JS bundle, so the app can
  mount them as a static route (resolved via ``importlib.resources``, no copy);
- cache-busted asset URLs keyed to the installed ``fastblocks-ui`` version; and
- a set of template globals (the htmy component classes plus the string helpers)
  to register once on the FastBlocks/Jinja environment.

Example (FastBlocks/Starlette-style)::

    from fastblocks_htmy.fastblocks import asset_paths, template_globals

    app.mount(
        "/static/fastblocks-ui",
        StaticFiles(directory=asset_paths()["root"]),
        name="fastblocks-ui",
    )
    templates.env.globals.update(template_globals())

Then in a FastBlocks template::

    <link rel="stylesheet" href="[[ fastblocks_ui_css ]]">
    [[ Button(text="Save", variant="primary") ]]
"""

from __future__ import annotations

from pathlib import Path

import fastblocks_ui

from .. import Button, Container, Field, Table


def asset_paths() -> dict[str, Path]:
    """Return on-disk paths of the shipped fastblocks-ui assets (static root + files)."""
    css = Path(fastblocks_ui.get_css_path())
    return {
        "root": Path(fastblocks_ui.get_static_path()),
        "css": css,
        "js": Path(fastblocks_ui.get_js_path()),
    }


def asset_urls(*, mount: str = "/static/fastblocks-ui", cache_bust: bool = True) -> dict[str, str]:
    """Return cache-busted static URLs for the assets under ``mount``."""
    suffix = f"?v={fastblocks_ui.__version__}" if cache_bust else ""
    return {
        "css": f"{mount}/css/fastblocks-ui.css{suffix}",
        "js": f"{mount}/js/enhance.js{suffix}",
    }


def template_globals() -> dict[str, object]:
    """Globals to register on a FastBlocks/Jinja (``[[ ]]``) environment.

    Exposes both the typed htmy component classes and the zero-dependency string
    helpers (handy for quick fragments), plus ready-made asset URLs.
    """
    urls = asset_urls()
    return {
        # Typed htmy components
        "Button": Button,
        "Container": Container,
        "Field": Field,
        "Table": Table,
        # String helpers for quick fragments
        "ui_button": fastblocks_ui.button,
        "ui_card": fastblocks_ui.card,
        "ui_field": fastblocks_ui.field,
        "ui_alert": fastblocks_ui.alert,
        # Asset URLs
        "fastblocks_ui_css": urls["css"],
        "fastblocks_ui_js": urls["js"],
    }
