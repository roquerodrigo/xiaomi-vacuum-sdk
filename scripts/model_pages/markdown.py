"""Small Markdown building blocks."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Iterable, Mapping, Sequence

#: Names that say more than the slug they replace.
_LABELS: Mapping[str, str] = {
    "sweep_mop_type": "Cleaning mode",
    "map_obj_name": "Map object name",
    "user_define_sweep_config": "Custom cleanings",
    "start_user_define_sweep": "Start custom cleaning",
    "start_dust_arrest": "Empty the dust bin",
    "identify": "Locate",
}


def table(header: Sequence[str], rows: Iterable[Sequence[str]]) -> str:
    """Return a Markdown table, escaping the pipes of its cells."""
    lines = [header, ["---"] * len(header), *rows]

    return "\n".join(
        f"| {' | '.join(cell.replace('|', r'\|') for cell in line)} |" for line in lines
    )


def label(slug: str) -> str:
    """Turn ``fan_speed`` into ``Fan speed``."""
    return _LABELS.get(slug) or slug.replace("_", " ").capitalize()


def code(value: str | int) -> str:
    """Return the value as inline code."""
    return f"`{value}`"
