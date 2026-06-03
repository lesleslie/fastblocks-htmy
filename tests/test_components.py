"""Render + parity tests for the htmy components."""

from __future__ import annotations

import asyncio

import fastblocks_ui
from htmy import HTMY

from fastblocks_htmy import Button, Container, Field, Table
from fastblocks_htmy.fastblocks import asset_paths, asset_urls, template_globals


def render(component: object) -> str:
    return asyncio.run(HTMY().render(component))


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


def test_container_wraps_safe_content() -> None:
    html = render(Container(content=fastblocks_ui.button("x"), fluid=True))
    assert 'class="ui-container is-fluid"' in html
    assert "ui-button" in html  # nested SafeHTML not escaped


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
