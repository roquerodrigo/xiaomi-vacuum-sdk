# xiaomi-vacuum-sdk

Async Python SDK for **Xiaomi MIoT robot vacuums**, built as the single
replacement for `python-miio` and `vacuum-map-parser-xiaomi` in the
`ha-xiaomi-vacuum` Home Assistant integration. Two bounded contexts:

- **`miot/`** — local control over the encrypted MIoT UDP protocol
  (port 54321): handshake, AES-128-CBC payload cipher, `miIO.info`,
  `get_properties`, `set_properties`, `action`, plus `send` for one raw
  miIO command (pre-MIoT models such as `rockrobo.vacuum.v1`). Async-native
  (asyncio datagram transport), no executor needed. No python-miio device
  classes, discovery, CLI or cloud.
- **`map/`** — cloud map blob to PNG: AES-CBC decrypt (key derived from
  model + device id, including the `xiaomi.` → `mi.` model-key quirk),
  optional `{"data": "<base64>"}` envelope unwrap, zlib inflate, JSON
  payload parse into typed `MapData`, PIL render to PNG bytes (or to a
  `RenderedMap` carrying the `MapData` and `CoordinateSystem` behind the
  image, so consumers never parse the same blob twice). Rendering is
  CPU-bound and sync — consumers wrap it in an executor. Dreame-built
  models (e.g. `xiaomi.vacuum.c102gl`) use a different blob — url-safe
  base64 zlib frame with a 27-byte header, a segment/wall pixel grid and a
  JSON trailer — decoded by `DreameMapDecoder` into the same `MapData`
  (plus `segments`) and drawn via `MapRenderer.render_map_data`.
  Roborock-built models (e.g. `rockrobo.vacuum.v1`) upload a gzip stream of
  the Roborock `rr` block format, decoded by `RoborockMapDecoder` the same
  way.

Supported devices are whatever the consumer maps: the SDK is model-agnostic
and takes property/action addresses as input. Reference models are the
X20 Max (`xiaomi.vacuum.d109gl`) and S20+ (`xiaomi.vacuum.b108gl`).

## Always read `CODE_STYLE.md` first

Before creating, renaming or restructuring any file/class/function, **read
[`CODE_STYLE.md`](./CODE_STYLE.md)**. It is the single source of truth for
conventions: language, file organisation, naming, typing, imports,
docstrings, comments, logging, error messages, public API surface,
conventional commits, packaging, testing, lint workflow.

## Verification workflow

After every code change, always run lint then tests, in that order, before
declaring the task done:

```bash
uv run ruff format . && uv run ruff check . --fix && uv run mypy
uv run pytest
```

Both gates mirror CI. Skip this only when the change literally cannot
affect lint or tests (e.g., README-only edits).

## Documentation site

`docs/` and `zensical.toml` build <https://www.rodrigoroque.dev/xiaomi-vacuum-sdk/>:
guides written by hand, an API reference taken from the docstrings (Markdown,
so no `:class:` roles) and one page per vacuum model. The README only has the
essentials and links to the site.

The model pages (`docs/models/`, not committed) are written by
`scripts/model_pages` from the specs of `ha-xiaomi-vacuum`, the single place
where the addresses are kept: **never write an address table by hand**. The
integration needs Python 3.14, so the build does too:

```bash
uv sync --python 3.14 --group docs
uv run python -m scripts.model_pages ../ha-xiaomi-vacuum
uv run zensical build --strict --clean   # or: zensical serve
```

`.github/workflows/docs.yml` builds the site on every pull request and
publishes it after each release, with the specs of the integration's latest
release. To publish without releasing, such as for a new vacuum model, run it
by hand with the tag or branch to publish. A new model is linked from the model
list by itself; add it to `nav` in `zensical.toml` for the sidebar.

## Downstream consumer

This package is published to PyPI and consumed by the `ha-xiaomi-vacuum`
Home Assistant integration (sibling repo), which pins an **exact** version
(`xiaomi-vacuum-sdk==X.Y.Z`) in both its `pyproject.toml` and
`custom_components/xiaomi_vacuum/manifest.json`. A new release here does
not reach the integration until that pin is bumped there.

Runtime dependencies stay floor-only (`>=`, never `==`, never an upper
bound): Home Assistant pins its own transitive dependencies exactly, and a
cap here would conflict the moment HA moves first. `cryptography` and
`pillow` are both shipped by HA core, so the SDK adds no real install cost
inside HA.

## Testing

The suite is fully offline: the client talks to an in-process fake vacuum
(`FakeVacuum` in `tests/conftest.py`) over a real loopback UDP socket,
packet tests pin golden vectors that must match python-miio's bytes
exactly, and map tests use golden encrypted blobs generated with the
reference parser (`vacuum-map-parser-xiaomi`), inlined in
`tests/map_fixtures.py`. Roborock blobs are built block by block in
`tests/roborock_fixtures.py`; the expected values were cross-checked against
`vacuum-map-parser-roborock`.
Live validation against real vacuums happens via
`examples/`, which read host/token from `.env` (never committed).
