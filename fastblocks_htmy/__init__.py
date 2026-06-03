"""FastBlocks htmy: type-safe htmy components over the fastblocks-ui design system."""

from __future__ import annotations

import warnings
from importlib.metadata import PackageNotFoundError
from importlib.metadata import version as _dist_version

from .base import FastBlocksComponent
from .layout import Container
from .ui import Button, Field, Table

try:
    __version__ = _dist_version("fastblocks-htmy")
except PackageNotFoundError:  # running from a source checkout without an install
    __version__ = "0.0.0+dev"

# Tested compatibility range for the fastblocks-ui dependency. The hard guard is the
# pyproject pin; this import-time check is a friendly warning for runtime skew
# (e.g. `pip install fastblocks-htmy` against a newer fastblocks-ui).
_UI_MIN = (0, 5)
_UI_MAX = (0, 6)


def _check_fastblocks_ui() -> None:
    try:
        installed = _dist_version("fastblocks-ui")
    except PackageNotFoundError:
        return
    try:
        major, minor = (int(part) for part in installed.split(".")[:2])
    except ValueError:
        return
    if not (_UI_MIN <= (major, minor) < _UI_MAX):
        warnings.warn(
            f"fastblocks-htmy {__version__} is tested against fastblocks-ui "
            f">={_UI_MIN[0]}.{_UI_MIN[1]},<{_UI_MAX[0]}.{_UI_MAX[1]}; "
            f"found {installed}.",
            RuntimeWarning,
            stacklevel=2,
        )


_check_fastblocks_ui()

__all__ = [
    "Button",
    "Container",
    "FastBlocksComponent",
    "Field",
    "Table",
    "__version__",
]
