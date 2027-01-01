"""The page that lists the vacuum models."""

from __future__ import annotations

from typing import TYPE_CHECKING

from scripts.model_pages.markdown import code, table

if TYPE_CHECKING:
    from collections.abc import Iterable

    from scripts.model_pages.model_spec import ModelSpec

_INTRODUCTION = """\
# Vacuum models

Where each property and action sits on the models known to work with this SDK. For another
model, see [Finding addresses](../addresses.md).

!!! note

    Models of the same family share addresses, and not every one of them has been confirmed on
    a physical unit of every model. Read a property before relying on it, and try an action
    while you can see the vacuum."""


def page_name(spec: ModelSpec) -> str:
    """Return the file name of the model's page, such as ``d109gl.md``."""
    vendor, _, short_name = spec.model.partition(".vacuum.")

    return f"{short_name}.md" if vendor == "xiaomi" else f"{vendor}-{short_name}.md"


def index_page(specs: Iterable[ModelSpec]) -> str:
    """Return the Markdown page that links to the page of every model."""
    rows = sorted((f"[{spec.name}]({page_name(spec)})", code(spec.model)) for spec in specs)

    return f"{_INTRODUCTION}\n\n{table(('Vacuum', 'Model id'), rows)}\n"
