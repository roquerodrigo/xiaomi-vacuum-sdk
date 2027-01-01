"""Rows of the actions that clean chosen rooms."""

from __future__ import annotations

from dataclasses import fields
from typing import TYPE_CHECKING

from scripts.model_pages.markdown import code, label

if TYPE_CHECKING:
    from collections.abc import Iterator, Mapping

    from scripts.model_pages.model_spec import Binding, ModelSpec

#: Name and input of each step, by flow and field of the flow.
_STEPS: Mapping[tuple[str, str], tuple[str, str]] = {
    ("DirectRoomSweep", "action"): (
        "Clean rooms",
        'piid {in_piid}: the room ids in one string, such as `"1,3"`',
    ),
    ("DreameSegmentClean", "action"): (
        "Clean rooms",
        (
            "piid {mode_piid}: `18`; piid {data_piid}: JSON string "
            '`{{"selects": [[<room id>, <repeats>, <fan speed>, <mop water level>, <order>]]}}`'
        ),
    ),
    ("ConfigThenCustomSweep", "set_room_clean_configs"): (
        "Choose the rooms to clean",
        (
            'JSON string `{{"room_attrs": [...]}}` as a bare value: every room of '
            "Room information as an object, with `on` set to true in the chosen ones"
        ),
    ),
    ("ConfigThenCustomSweep", "start_custom_sweep"): (
        "Clean the chosen rooms",
        "",
    ),
}


def room_cleaning_rows(spec: ModelSpec) -> Iterator[tuple[str, str, str, str]]:
    """Yield name, siid, aiid and input of each action of the model's room cleaning."""
    flow = spec.room_cleaning
    if flow is None:
        return

    for field in fields(flow):
        address: Binding = getattr(flow, field.name)
        name, input_note = _STEPS.get((type(flow).__name__, field.name), (label(field.name), ""))
        yield (
            name,
            code(address["siid"]),
            code(address["aiid"]),
            input_note.format_map(address),
        )
