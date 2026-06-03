# FastBlocks htmy

Type-safe [htmy](https://pypi.org/project/htmy/) components and a FastBlocks adapter
built on top of the [`fastblocks-ui`](https://github.com/lesleslie/fastblocks-ui)
design system.

`fastblocks-htmy` is the **FastBlocks-native** layer: where `fastblocks-ui` ships the
CSS and zero-dependency string helpers, this package wraps them in typed, composable
htmy components and provides the adapter that registers assets and template globals
with a FastBlocks app (ACB `[[ ]]` delimiters).

> **Design principle:** this is a *thin* wrapper. It never reimplements styling —
> every component renders the corresponding `fastblocks-ui` helper output wrapped in
> htmy's `SafeStr`. A parity test enforces that the two layers can't diverge.

## Status

Alpha scaffold. Phase 1 components: `Button`, `Container`, `Table`, `Field`, plus the
FastBlocks adapter (`asset_paths`, `asset_urls`, `template_globals`).

## Install

```bash
pip install fastblocks-htmy   # pulls fastblocks-ui (>=0.5,<0.6) and htmy
```

## Usage

```python
import asyncio
from htmy import HTMY
from fastblocks_htmy import Button

html = asyncio.run(HTMY().render(Button("Save", variant="primary")))
# -> '<button class="ui-button is-primary" type="button">Save</button>'
```

### FastBlocks integration

```python
from fastblocks_htmy.fastblocks import asset_paths, asset_urls, template_globals

# Mount the shipped fastblocks-ui assets (resolved from the installed wheel):
app.mount("/static/fastblocks-ui", StaticFiles(directory=asset_paths()["root"]))

# Register components + helpers as template globals (cache-busted asset URLs included):
templates.env.globals.update(template_globals())
```

```html
<link rel="stylesheet" href="[[ fastblocks_ui_css ]]">
[[ Button(text="Save", variant="primary") ]]
```

## Relationship to fastblocks-ui

| Package | Role | Dependencies |
| --- | --- | --- |
| `fastblocks-ui` | CSS + tokens + manifest + string helpers | none (zero runtime deps) |
| `fastblocks-htmy` | typed htmy components + FastBlocks adapter | `fastblocks-ui`, `htmy` |

See the architecture decision record in
[`fastblocks-ui/docs/roadmap.md`](https://github.com/lesleslie/fastblocks-ui/blob/main/docs/roadmap.md).

## License

BSD-3-Clause
