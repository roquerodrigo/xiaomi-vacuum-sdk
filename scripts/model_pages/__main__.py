"""
Builds one documentation page per vacuum model.

The addresses come from a checkout of the ha-xiaomi-vacuum integration, which
keeps them, so that they are written in a single place:

    uv run --group docs python -m scripts.model_pages ../ha-xiaomi-vacuum
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from scripts.model_pages.index_page import index_page, page_name
from scripts.model_pages.model_page import model_page
from scripts.model_pages.model_pages_error import ModelPagesError
from scripts.model_pages.spec_loader import load_model_specs

_DEFAULT_OUTPUT = Path(__file__).parents[2] / "docs" / "models"


def main(arguments: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m scripts.model_pages")
    parser.add_argument("checkout", type=Path, help="checkout of ha-xiaomi-vacuum")
    parser.add_argument("--output", type=Path, default=_DEFAULT_OUTPUT)
    options = parser.parse_args(arguments)
    checkout: Path = options.checkout
    output: Path = options.output

    try:
        specs = load_model_specs(checkout).values()
    except ModelPagesError as error:
        print(error, file=sys.stderr)

        return 1

    pages = {page_name(spec): model_page(spec) for spec in specs}
    pages["index.md"] = index_page(specs)
    _write(output, pages)
    print(f"Wrote {len(pages)} pages to {output}")

    return 0


def _write(output: Path, pages: dict[str, str]) -> None:
    output.mkdir(parents=True, exist_ok=True)
    for name, content in pages.items():
        part = output / f"{name}.part"
        part.write_text(content, encoding="utf-8")
        part.replace(output / name)

    for page in output.glob("*.md"):
        if page.name not in pages:
            page.unlink()


if __name__ == "__main__":
    sys.exit(main())
