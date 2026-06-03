"""Base class for FastBlocks htmy components."""

from __future__ import annotations

from htmy import Component, Context, SafeStr


class FastBlocksComponent:
    """Base for thin htmy wrappers over the ``fastblocks-ui`` string helpers.

    Subclasses implement :meth:`_markup` to return HTML produced by a
    ``fastblocks-ui`` helper. The result is wrapped in htmy's ``SafeStr`` so it
    renders without re-escaping. Styling is **never** reimplemented here — it comes
    entirely from the ``fastblocks-ui`` CSS bundle, which keeps this layer a thin,
    type-safe veneer that cannot drift from the design system.
    """

    def _markup(self, context: Context) -> str:
        raise NotImplementedError

    def htmy(self, context: Context) -> Component:
        return SafeStr(self._markup(context))
