"""Render + parity tests for the htmy components."""

from __future__ import annotations

import asyncio
import dataclasses
import subprocess
import sys
from pathlib import Path

import fastblocks_ui
from htmy import Renderer

from fastblocks_htmy import (
    Alert,
    Breadcrumb,
    Button,
    Card,
    Checkbox,
    Column,
    Columns,
    Container,
    Dialog,
    Dropdown,
    Field,
    Footer,
    Hero,
    Input,
    Level,
    Media,
    Navbar,
    Pagination,
    Progress,
    Section,
    Select,
    Switch,
    Table,
    Tabs,
    Tile,
    Title,
    ValidationSummary,
)
from fastblocks_htmy.fastblocks import (
    asset_paths,
    asset_urls,
    inline_css,
    inline_js,
    template_globals,
)


def render(component: object) -> str:
    return asyncio.run(Renderer().render(component))


def test_button_renders_ui_classes() -> None:
    html = render(Button("Save", variant="primary"))
    assert '<button class="ui-button is-primary"' in html
    assert "Save" in html


def test_button_parity_with_string_helper() -> None:
    # The htmy wrapper must emit EXACTLY the fastblocks-ui helper output (no drift).
    html = render(Button("Go", variant="success", size="large"))
    assert html == str(fastblocks_ui.button("Go", variant="success", size="large"))


def test_button_as_link() -> None:
    html = render(Button("Docs", href="/docs"))
    assert html.startswith("<a ")
    assert 'href="/docs"' in html


def test_table_renders() -> None:
    html = render(Table(headers=["A"], rows=[["1"]], striped=True))
    assert "ui-table is-striped" in html
    assert "<td>1</td>" in html


def test_table_parity_with_string_helper() -> None:
    kwargs = dict(headers=["A"], rows=[["1"]], striped=True, hoverable=True)
    html = render(Table(**kwargs))
    assert html == str(fastblocks_ui.table(**kwargs))


def test_field_renders_and_wires_aria() -> None:
    html = render(
        Field(
            label="Email",
            error_text="Required",
            control_html=fastblocks_ui.input(id="email"),
            control_id="email",
        )
    )
    assert "ui-field__label" in html
    assert 'aria-invalid="true"' in html


def test_field_parity_with_string_helper() -> None:
    control = fastblocks_ui.input(id="email")
    kwargs = dict(
        label="Email", error_text="Required", control_html=control, control_id="email"
    )
    html = render(Field(**kwargs))
    assert html == str(fastblocks_ui.field(**kwargs))


def test_container_wraps_safe_content() -> None:
    html = render(Container(content=fastblocks_ui.button("x"), fluid=True))
    assert 'class="ui-container is-fluid"' in html
    assert "ui-button" in html  # nested SafeHTML not escaped


def test_container_parity_with_string_helper() -> None:
    content = fastblocks_ui.button("x")
    html = render(Container(content=content, fluid=True))
    assert html == str(fastblocks_ui.container(content, fluid=True))


class TestGeneratedComponentParity:
    """WS-16: `fastblocks_htmy/{ui,layout}/_generated.py` components must emit
    byte-identical output to their `fastblocks_ui` helper -- same guarantee
    `test_button_parity_with_string_helper` established for the hand-written
    wrappers, extended to the manifest-driven codegen set.
    """

    def test_card(self) -> None:
        assert render(Card(header="H", body="B")) == str(
            fastblocks_ui.card(header="H", body="B")
        )

    def test_alert(self) -> None:
        assert render(Alert("hi", variant="danger")) == str(
            fastblocks_ui.alert("hi", variant="danger")
        )

    def test_progress(self) -> None:
        assert render(Progress(50, variant="success")) == str(
            fastblocks_ui.progress(50, variant="success")
        )

    def test_dialog(self) -> None:
        # `id` is required as of fastblocks-ui 0.8.0: the dialog is opened by
        # `command="show-modal" commandfor="{id}"`, so it needs a stable target.
        assert render(Dialog("content", id="d", title="T")) == str(
            fastblocks_ui.dialog("content", id="d", title="T")
        )

    def test_pagination(self) -> None:
        assert render(Pagination(3, 10)) == str(fastblocks_ui.pagination(3, 10))

    def test_checkbox(self) -> None:
        assert render(Checkbox(label="L", checked=True)) == str(
            fastblocks_ui.checkbox(label="L", checked=True)
        )

    def test_switch(self) -> None:
        assert render(Switch(label="S")) == str(fastblocks_ui.switch(label="S"))

    def test_input(self) -> None:
        assert render(Input(value="v")) == str(fastblocks_ui.input(value="v"))

    def test_hero(self) -> None:
        assert render(Hero("T", subtitle="S")) == str(
            fastblocks_ui.hero("T", subtitle="S")
        )

    def test_section(self) -> None:
        assert render(Section("c", size="large")) == str(
            fastblocks_ui.section("c", size="large")
        )

    def test_footer(self) -> None:
        assert render(Footer("c")) == str(fastblocks_ui.footer("c"))

    def test_level(self) -> None:
        assert render(Level(left="L", right="R")) == str(
            fastblocks_ui.level(left="L", right="R")
        )

    def test_media(self) -> None:
        assert render(Media("c", image="img")) == str(
            fastblocks_ui.media("c", image="img")
        )

    def test_tile(self) -> None:
        assert render(Tile("c", size="6")) == str(fastblocks_ui.tile("c", size="6"))

    def test_title(self) -> None:
        assert render(Title("T", size="large")) == str(
            fastblocks_ui.title("T", size="large")
        )

    def test_column(self) -> None:
        assert render(Column("c", size="6", offset="2")) == str(
            fastblocks_ui.column("c", size="6", offset="2")
        )


class TestHandWrittenCarveOutParity:
    """WS-16 carve-outs (shape codegen can't mirror mechanically) -- same
    byte-identical parity guarantee, verified by hand instead of generated.
    """

    def test_columns(self) -> None:
        col = fastblocks_ui.column("a", size="6")
        assert render(Columns([col])) == str(fastblocks_ui.columns(col))

    def test_select(self) -> None:
        assert render(Select([("a", "A")], value="a")) == str(
            fastblocks_ui.select([("a", "A")], value="a")
        )

    def test_tabs(self) -> None:
        items = [("t1", "Tab 1", "content")]
        assert render(Tabs(items)) == str(fastblocks_ui.tabs(items))

    def test_dropdown(self) -> None:
        items = [("Home", "/")]
        assert render(Dropdown(items, id="m")) == str(
            fastblocks_ui.dropdown(items, id="m")
        )

    def test_navbar(self) -> None:
        items = [("Home", "/")]
        assert render(Navbar(brand="B", items=items)) == str(
            fastblocks_ui.navbar("B", items)
        )

    def test_breadcrumb(self) -> None:
        items = [("Home", "/"), ("Here", None)]
        assert render(Breadcrumb(items)) == str(fastblocks_ui.breadcrumb(items))

    def test_validation_summary(self) -> None:
        errors = {"name": "Required"}
        assert render(ValidationSummary(errors)) == str(
            fastblocks_ui.validation_summary(errors)
        )


def test_generated_components_are_in_sync_with_manifest() -> None:
    """WS-16 drift gate: `fastblocks_htmy/{ui,layout}/_generated.py` are
    regenerated from fastblocks-ui's manifest by
    `scripts/generate_components.py`. If either file is edited by hand, or
    the manifest changes without regenerating, this fails.
    """
    repo_root = Path(__file__).resolve().parents[1]
    result = subprocess.run(
        [
            sys.executable,
            str(repo_root / "scripts" / "generate_components.py"),
            "--check",
        ],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stdout + result.stderr


def test_adapter_asset_urls_are_cache_busted() -> None:
    urls = asset_urls()
    assert urls["css"].startswith("/static/fastblocks-ui/css/fastblocks-ui.css")
    assert "?v=" in urls["css"]


def test_adapter_asset_paths_exist() -> None:
    paths = asset_paths()
    assert paths["css"].is_file()
    assert paths["js"].is_file()


def test_adapter_template_globals() -> None:
    globals_ = template_globals()
    assert globals_["Button"] is Button
    assert callable(globals_["ui_button"])
    assert "fastblocks_ui_css" in globals_
    assert "fastblocks_ui_css_inline" in globals_
    assert "fastblocks_ui_js" in globals_
    assert "fastblocks_ui_js_inline" in globals_


def test_adapter_inline_css_wraps_real_bundle() -> None:
    markup = inline_css()
    html = str(markup)
    assert html.startswith("<style>")
    assert html.rstrip().endswith("</style>")
    # Same real bundle asset_paths()["css"] points at -- not a separate copy that
    # could drift from it.
    real_css = asset_paths()["css"].read_text(encoding="utf-8")
    assert real_css in html


def test_adapter_inline_css_is_safe_markup() -> None:
    # Must implement __html__ (fastblocks_ui.SafeHTML) so it renders unescaped
    # through a Jinja `[[ ... ]]` global -- a plain str would get HTML-escaped
    # and show up as literal "&lt;style&gt;" text instead of a real style tag.
    assert hasattr(inline_css(), "__html__")


def test_adapter_template_globals_inline_css_is_safe_markup() -> None:
    globals_ = template_globals()
    assert hasattr(globals_["fastblocks_ui_css_inline"], "__html__")


def test_adapter_inline_js_wraps_real_enhance_js() -> None:
    markup = inline_js()
    html = str(markup)
    assert html.startswith('<script type="module">')
    assert html.rstrip().endswith("</script>")
    # Real enhance.js -- deliberately NOT fastblocks_ui.get_js_path() (the thin
    # fastblocks-ui.js wrapper), whose relative `from './enhance.js'` import
    # wouldn't resolve once inlined into an arbitrary page.
    real_js = (Path(fastblocks_ui.get_static_path()) / "js" / "enhance.js").read_text(
        encoding="utf-8"
    )
    assert real_js in html


def test_adapter_inline_js_is_safe_markup() -> None:
    assert hasattr(inline_js(), "__html__")


def test_adapter_template_globals_inline_js_is_safe_markup() -> None:
    globals_ = template_globals()
    assert hasattr(globals_["fastblocks_ui_js_inline"], "__html__")


def test_generated_annotations_resolve() -> None:
    """Every annotation in the generated modules must name something importable.

    `from __future__ import annotations` makes annotations lazy strings, so a
    generated module referencing a type it never imported still imports
    cleanly -- the breakage only shows up in `get_type_hints()`, dataclass
    `eval_str`, and type checkers. `scripts/generate_components.py` gated its
    imports on a hardcoded `IMPORTABLE_TYPES` allowlist, so `HeadingLevel`
    (added to fastblocks-ui in the 0.6.0 heading-level fix) was referenced but
    never imported.
    """
    import typing

    from fastblocks_htmy.layout import _generated as layout_generated
    from fastblocks_htmy.ui import _generated as ui_generated

    unresolved: list[str] = []
    for module in (layout_generated, ui_generated):
        for name, obj in vars(module).items():
            if not (isinstance(obj, type) and dataclasses.is_dataclass(obj)):
                continue
            if obj.__module__ != module.__name__:
                continue
            try:
                typing.get_type_hints(obj)
            except NameError as exc:
                unresolved.append(f"{module.__name__}.{name}: {exc}")

    assert not unresolved, (
        "generated dataclasses reference undefined names:\n" + "\n".join(unresolved)
    )


def test_components_accept_class_and_arbitrary_attrs() -> None:
    """The typed layer must be able to carry htmx attributes and stable ids.

    Without this the whole package is unusable for the framework it targets:
    FastBlocks is an HTMX-first stack, and no component could emit `hx-get`,
    `hx-target`, or even an `id` for a swap target.
    """
    html = asyncio.run(
        Renderer().render(
            Button(
                "Save",
                variant="primary",
                class_="extra",
                attrs={"id": "save-btn", "hx-post": "/save", "hx-target": "#result"},
            )
        )
    )
    assert 'id="save-btn"' in html
    assert 'hx-post="/save"' in html
    assert 'hx-target="#result"' in html
    assert "extra" in html
    assert "ui-button" in html  # base class preserved


def test_generated_components_also_accept_attrs() -> None:
    """Not just the hand-written carve-outs -- the codegen must emit it too."""
    from fastblocks_htmy import Alert

    html = asyncio.run(
        Renderer().render(
            Alert(
                "Saved", variant="success", attrs={"id": "flash", "hx-swap-oob": "true"}
            )
        )
    )
    assert 'id="flash"' in html
    assert 'hx-swap-oob="true"' in html


def test_button_field_name_matches_the_manifest() -> None:
    """`Button` used `text` where the manifest -- the cross-repo contract --
    says `label`. The manifest is what the codegen reads, so a hand-written
    carve-out deviating from it breaks the contract it is meant to honour."""
    import dataclasses

    manifest = {c["name"]: c for c in fastblocks_ui.COMPONENT_MANIFEST["components"]}
    expected = [p["name"] for p in manifest["button"]["params"] if p.get("required")]
    actual = [f.name for f in dataclasses.fields(Button)]
    for name in expected:
        assert name in actual, (
            f"Button is missing manifest param {name!r}; has {actual}"
        )
