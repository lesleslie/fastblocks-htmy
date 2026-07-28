"""Type-safe Menu component over ``fastblocks_ui.menu``.

Hand-written (WS-16 carve-out): ``items`` is ``list[tuple[object, object]]``
(label, href) -- outside codegen's flat-field scope.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from fastblocks_ui import menu as _menu
from htmy import Context

from ..base import FastBlocksComponent


@dataclass
class Menu(FastBlocksComponent):
    """A disclosure/navigation menu. Thin wrapper over :func:`fastblocks_ui.menu`.

    ``items`` is a list of ``(text, href)`` tuples, matching the helper
    exactly.
    """

    items: list[tuple[object, object]] = field(default_factory=list)
    label: str = "Menu"
    custom_element: bool = False

    class_: object = None
    attrs: dict[str, Any] = field(default_factory=dict)

    def _markup(self, context: Context) -> str:
        return str(
            _menu(self.items, label=self.label, custom_element=self.custom_element)
        )
