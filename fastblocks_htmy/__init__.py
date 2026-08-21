"""Deprecated shim — fastblocks-htmy 0.6.x.

The typed component layer (32 component classes + ``FastBlocksComponent`` base)
was absorbed into fastblocks 0.31.x proper
(``fastblocks.adapters.templates.htmy_components``). This 0.6.x release of
``fastblocks-htmy`` is a shim-only package that re-exports those symbols so
existing ``import fastblocks_htmy`` code keeps working through the
deprecation cycle.

To migrate:

- ``pip uninstall fastblocks-htmy`` (optional, after you switch imports)
- Update imports from ``fastblocks_htmy`` to
  ``fastblocks.adapters.templates.htmy_components`` (same 34-name surface)
- Install ``fastblocks>=0.31.0`` (auto-installed via the shim's
  ``fastblocks>=0.31.0`` runtime dep, but pinning it explicitly is cleaner)

The shim emits a ``DeprecationWarning`` on every import. The
``fastblocks-htmy 0.5.x`` release remains installable indefinitely for
callers who want the last full implementation.

PyPI safety: 0.6.x is a one-way-door PyPI publish. See
``docs/superpowers/plans/2026-08-21-style-renderer-architecture.md §C5``
for supply-chain mitigations (PyPI 2FA required, PEP 740 attestations,
hash-pinned installs in production).
"""

from __future__ import annotations

import warnings

try:
    from fastblocks.adapters.templates.htmy_components import (
        Alert,
        Breadcrumb,
        Burger,
        Button,
        Card,
        Checkbox,
        Column,
        Columns,
        Container,
        Dialog,
        Drawer,
        Dropdown,
        FastBlocksComponent,
        Field,
        Footer,
        Hero,
        Input,
        Level,
        Media,
        NavGroups,
        NavList,
        Navbar,
        Pagination,
        Progress,
        Section,
        Select,
        Shell,
        Switch,
        Table,
        Tabs,
        Tile,
        Title,
        ValidationSummary,
    )
except ImportError as exc:  # pragma: no cover -- defensive only
    raise ImportError(
        "fastblocks-htmy 0.6.x is a shim-only release. Install "
        "fastblocks>=0.31.0 to use the typed components, or pin "
        "fastblocks-htmy<0.6 for the last full implementation."
    ) from exc

warnings.warn(
    "fastblocks-htmy is deprecated; import from "
    "fastblocks.adapters.templates.htmy_components instead.",
    DeprecationWarning,
    stacklevel=2,
)

__version__ = "0.6.0"

__all__ = [
    "Alert",
    "Breadcrumb",
    "Burger",
    "Button",
    "Card",
    "Checkbox",
    "Column",
    "Columns",
    "Container",
    "Dialog",
    "Drawer",
    "Dropdown",
    "FastBlocksComponent",
    "Field",
    "Footer",
    "Hero",
    "Input",
    "Level",
    "Media",
    "NavGroups",
    "NavList",
    "Navbar",
    "Pagination",
    "Progress",
    "Section",
    "Select",
    "Shell",
    "Switch",
    "Table",
    "Tabs",
    "Tile",
    "Title",
    "ValidationSummary",
    "__version__",
]
