"""FastBlocks framework integration (asset wiring + template globals)."""

from __future__ import annotations

from .adapter import (
    asset_paths,
    asset_urls,
    inline_css,
    inline_js,
    register_with_htmy_adapter,
    template_globals,
    trusted_components,
)

__all__ = [
    "asset_paths",
    "asset_urls",
    "inline_css",
    "inline_js",
    "register_with_htmy_adapter",
    "template_globals",
    "trusted_components",
]
