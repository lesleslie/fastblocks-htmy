"""Integration test for the two documented FastBlocks template paths (WS-15).

Background (see fastblocks-ui/docs/roadmap.md's cross-repo remediation plan):
the README previously showed `[[ Button(label="Save") ]]` as if it already
worked as a bare template expression. Two independent things needed checking:

1. Does the plain string-helper path (`ui_button` etc., registered via
   `template_globals()` on an ordinary Jinja environment) actually render
   correctly?
2. Does a bare, directly-instantiated typed htmy component (`Button(...)`)
   render correctly when handed to a template engine's normal output
   mechanism, or does it print a Python repr?

FastBlocks pre-processes `[[ ... ]]` into `{{ ... }}` at the raw source-byte
level before Jinja ever parses a template (see
`fastblocks/adapters/templates/jinja2.py`'s `_apply_template_replacements`
and the `_TEMPLATE_REPLACEMENTS` table) rather than reconfiguring Jinja's
delimiter strings. That means a plain `jinja2.Environment` rendering
`{{ ... }}` templates is an accurate stand-in for what FastBlocks does
internally for *this specific question*, without needing the full
async/Oneiric/Redis-backed template stack.

**Scope note:** this test proves/disproves the "plain Jinja globals" path
(`env.globals.update(template_globals())`, then call `ui_button(...)` or a
bare `Button(...)` directly). It does NOT exercise FastBlocks' separate
file-discovery, AST-sandboxed `render_component()` registry
(`fastblocks/adapters/templates/{htmy,_htmy_components}.py`), which has a
distinct, still-open problem: that loader only allows `dataclasses`/`typing`
as top-level imports, and every component in this package imports
`fastblocks_ui`/`htmy`/`..base`. That is a separate architectural decision
(see the roadmap's WS-15 options (a)/(b)) and is not resolved by this test.
"""

from __future__ import annotations

import asyncio

import fastblocks_ui
import jinja2
import pytest

from fastblocks_htmy import Button
from fastblocks_htmy.fastblocks import template_globals


def _env(*, autoescape: bool, enable_async: bool = False) -> jinja2.Environment:
    env = jinja2.Environment(autoescape=autoescape, enable_async=enable_async)
    env.globals.update(template_globals())
    return env


def test_string_helper_renders_via_plain_jinja_global() -> None:
    """`ui_button(...)` (a plain function) works as an ordinary Jinja global."""
    env = _env(autoescape=False)
    template = env.from_string('{{ ui_button("Save", variant="primary") }}')
    assert template.render() == str(fastblocks_ui.button("Save", variant="primary"))


def test_string_helper_renders_with_autoescape_on() -> None:
    env = _env(autoescape=True)
    template = env.from_string('{{ ui_button("Save", variant="primary") }}')
    assert template.render() == str(fastblocks_ui.button("Save", variant="primary"))


def test_bare_typed_component_renders_correctly_not_as_repr() -> None:
    """A bare `Button(...)` expression must render markup, not a dataclass repr.

    Before `FastBlocksComponent` gained `__str__`/`__html__`, this rendered
    the HTML-escaped Python repr instead (confirmed by temporarily removing
    those methods while writing this test:
    `'Button(label=&#39;Save&#39;, variant=&#39;primary&#39;, ...)'`). This
    test is the permanent regression guard for that bug.
    """
    env = _env(autoescape=True)
    template = env.from_string('{{ Button(label="Save", variant="primary") }}')
    rendered = template.render()

    assert "Button(label=" not in rendered, (
        "bare Button(...) rendered as a Python repr instead of markup — "
        "the FastBlocksComponent.__str__/__html__ fallback regressed"
    )
    assert rendered == str(fastblocks_ui.button("Save", variant="primary"))


def test_bare_typed_component_renders_correctly_without_autoescape() -> None:
    env = _env(autoescape=False)
    template = env.from_string('{{ Button(label="Save", variant="primary") }}')
    assert template.render() == str(fastblocks_ui.button("Save", variant="primary"))


def test_bare_typed_component_renders_correctly_async() -> None:
    """Same assertion under `render_async`, matching FastBlocks' async pipeline."""
    env = _env(autoescape=True, enable_async=True)
    template = env.from_string('{{ Button(label="Save", variant="primary") }}')
    rendered = asyncio.run(template.render_async())
    assert rendered == str(fastblocks_ui.button("Save", variant="primary"))


def test_trusted_components_lists_every_manifest_component() -> None:
    """WS-16: every fastblocks-ui manifest component (plus the manifest's own
    `validation_summary` addition) should have a trusted-component entry --
    codegen'd or hand-written, this dict's key set is the coverage guarantee.
    """
    import json
    from pathlib import Path

    from fastblocks_htmy.fastblocks import trusted_components

    manifest = json.loads(Path(fastblocks_ui.get_manifest_path()).read_text())
    expected_names = {c["name"] for c in manifest["components"]}

    components = trusted_components()
    assert set(components) == expected_names
    assert components["button"] is Button


def test_ui_compat_range_matches_pyproject_pin() -> None:
    """WS-18 cross-repo reconciliation regression guard.

    `fastblocks_htmy._UI_MIN`/`_UI_MAX` (the friendly runtime-skew warning)
    previously drifted from the actual `pyproject.toml` dependency pin: the
    pin had already moved to `fastblocks-ui>=0.6,<0.7` (Phase 3.5's version
    bump) while the runtime constants were still `(0, 5)`/`(0, 6)` -- meaning
    installing exactly the pyproject-pinned fastblocks-ui version would have
    spuriously warned. Caught and fixed as part of the final cross-repo
    reconciliation pass; this test parses the real pin out of
    `pyproject.toml` so the two can't silently diverge again.
    """
    import re
    import sys
    from pathlib import Path

    import fastblocks_htmy

    # noqa rather than a deletion: UP036 is right that `requires-python =
    # ">=3.13"` makes the else branch dead for every *supported* interpreter,
    # which is exactly the case the branch is not for. See below.
    if sys.version_info >= (3, 11):  # noqa: UP036
        import tomllib
    else:
        # This package's own `requires-python = ">=3.13"` means stdlib
        # `tomllib` (3.11+) is always available for any Python version this
        # package actually claims to support -- `tomli` is NOT declared as a
        # dependency anywhere, deliberately: adding it just to support a
        # below-floor interpreter (e.g. a Python 3.10 sandbox used only to
        # verify this repo without a real 3.13 environment) isn't worth a
        # real dependency. Skip gracefully there instead of hard-failing.
        tomli = pytest.importorskip("tomli")
        tomllib = tomli  # type: ignore[assignment]

    pyproject_path = (
        Path(fastblocks_htmy.__file__).resolve().parents[1] / "pyproject.toml"
    )
    pyproject = tomllib.loads(pyproject_path.read_text(encoding="utf-8"))
    deps = pyproject["project"]["dependencies"]
    ui_dep = next(d for d in deps if d.startswith("fastblocks-ui"))

    match = re.match(r"fastblocks-ui>=(\d+)\.(\d+),<(\d+)\.(\d+)", ui_dep)
    assert match, f"unexpected dependency spec shape: {ui_dep!r}"
    min_major, min_minor, max_major, max_minor = (int(g) for g in match.groups())

    assert fastblocks_htmy._UI_MIN == (min_major, min_minor)
    assert fastblocks_htmy._UI_MAX == (max_major, max_minor)


def test_register_with_htmy_adapter_calls_register_trusted_components() -> None:
    """Duck-typed fake standing in for a real
    `fastblocks.adapters.templates.htmy.HTMYTemplates` instance (which can't
    be imported here — it pulls in `oneiric`, `starlette`, and friends that
    aren't part of this package's own dependency surface). Verifies the
    wiring function calls through with the expected shape; the registry
    behavior itself (trusted-component lookup, cache invalidation, discovery
    metadata) is verified directly against the real `fastblocks` source in
    the cross-repo remediation work, not here.
    """
    import asyncio

    from fastblocks_htmy.fastblocks import (
        register_with_htmy_adapter,
        trusted_components,
    )

    calls: list[dict[str, type]] = []

    class FakeHtmyAdapter:
        async def register_trusted_components(
            self, components: dict[str, type]
        ) -> None:
            calls.append(components)

    asyncio.run(register_with_htmy_adapter(FakeHtmyAdapter()))
    assert calls == [trusted_components()]


def test_explicit_htmy_render_matches_bare_global_output() -> None:
    """The "correct"/canonical path (`Renderer().render(...)`) and the bare-global
    fallback path must agree — parity, not just "both non-empty"."""
    from htmy import Renderer

    async def render() -> str:
        return await Renderer().render(Button(label="Save", variant="primary"))

    explicit = asyncio.run(render())
    bare = str(Button(label="Save", variant="primary"))
    assert explicit == bare
