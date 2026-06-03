"""Type-safe Button component over ``fastblocks_ui.button``."""

from __future__ import annotations

from dataclasses import dataclass

from fastblocks_ui import Size, Variant
from fastblocks_ui import button as _button
from htmy import Context

from ..base import FastBlocksComponent


@dataclass
class Button(FastBlocksComponent):
    """A button (or link styled as a button).

    Thin wrapper over :func:`fastblocks_ui.button`; emits identical markup.
    """

    text: str
    variant: Variant | None = None
    size: Size | None = None
    href: str | None = None
    type: str = "button"

    def _markup(self, context: Context) -> str:
        return str(
            _button(
                self.text,
                variant=self.variant,
                size=self.size,
                href=self.href,
                type=self.type,
            )
        )
