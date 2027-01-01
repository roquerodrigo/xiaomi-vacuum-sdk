"""The page of one vacuum model."""

from __future__ import annotations

import json
from dataclasses import fields
from typing import TYPE_CHECKING

from scripts.model_pages.markdown import code, label, table
from scripts.model_pages.room_cleaning import room_cleaning_rows
from scripts.model_pages.value_notes import code_list, property_note

if TYPE_CHECKING:
    from collections.abc import Iterator, Mapping

    from scripts.model_pages.model_spec import ActionBinding, Binding, Command, ModelSpec

_MIOT_EXAMPLE = """\
import asyncio

from xiaomi_vacuum_sdk import ActionAddress, MiotClient, PropertyAddress


async def main() -> None:
    client = MiotClient(host="192.0.2.10", token="ffffffffffffffffffffffffffffffff")
    try:
        state = await client.get_properties(
            {{
                "status": PropertyAddress(siid={status[siid]}, piid={status[piid]}),
                "battery_level": PropertyAddress(siid={battery[siid]}, piid={battery[piid]}),
            }}
        )
        print(state)

        # Locate: the vacuum plays a sound.
        await client.call_action(ActionAddress(siid={locate[siid]}, aiid={locate[aiid]}))
    finally:
        await client.close()


asyncio.run(main())"""

_COMMAND_EXAMPLE = """\
import asyncio

from xiaomi_vacuum_sdk import MiotClient


async def main() -> None:
    client = MiotClient(host="192.0.2.10", token="ffffffffffffffffffffffffffffffff")
    try:
        print(await client.send("{status[method]}"))

        # Locate: the vacuum plays a sound.
        await client.send("{method}", {params})
    finally:
        await client.close()


asyncio.run(main())"""

#: What the actions that take an input expect in it.
_ACTION_INPUTS: Mapping[str, str] = {
    "start_zone_sweep": (
        'JSON string `[{"blocks_region": [x1, y1, x2, y2, x3, y3, x4, y4], "blocks_attr": 0}]`, '
        "one item per rectangle, with its corners in map millimeters in the order left/top, "
        "left/bottom, right/bottom, right/top"
    ),
    "start_user_define_sweep": "the id of a custom cleaning saved in the app",
}


def model_page(spec: ModelSpec) -> str:
    """Return the Markdown page with every address the model is known to answer to."""
    actions = {
        field.name: binding
        for field in fields(spec.actions)
        if (binding := getattr(spec.actions, field.name)) is not None
    }
    uses_commands = "method" in spec.property_mapping["status"]
    sections = [
        f"# {spec.name}",
        f"Model id: {code(spec.model)}",
        *(_command_sections(spec, actions) if uses_commands else _address_sections(spec, actions)),
        "## Status codes",
        table(
            ("Code", "Status"),
            ((code(number), label(status)) for number, status in sorted(spec.status.items())),
        ),
    ]

    return "\n\n".join(sections) + "\n"


def _address_sections(spec: ModelSpec, actions: Mapping[str, ActionBinding]) -> Iterator[str]:
    yield _python(
        _MIOT_EXAMPLE.format(
            status=spec.property_mapping["status"],
            battery=spec.property_mapping["battery_level"],
            locate=actions["identify"],
        )
    )
    yield "## Properties"
    yield "Read them with `get_properties`, and change the settings with `set_property`."
    yield table(
        ("Property", "siid", "piid", "Value"),
        (
            (
                label(name),
                code(binding["siid"]),
                code(binding["piid"]),
                property_note(spec, name, binding),
            )
            for name, binding in spec.property_mapping.items()
        ),
    )
    yield "## Actions"
    yield "Call them with `call_action`."
    yield table(
        ("Action", "siid", "aiid", "Input"),
        (
            *(
                (
                    label(name),
                    code(binding["siid"]),
                    code(binding["aiid"]),
                    _action_input(spec, name, binding),
                )
                for name, binding in actions.items()
                if not isinstance(binding, tuple)
            ),
            *room_cleaning_rows(spec),
        ),
    )


def _action_input(spec: ModelSpec, name: str, binding: Binding) -> str:
    if "in_piid" not in binding:
        return ""

    remote_buttons: Mapping[str, int] = getattr(spec, "remote_buttons", {})
    note = code_list(remote_buttons) if name == "remote_control" else _ACTION_INPUTS.get(name, "")

    return f"piid {binding['in_piid']}" + (f": {note}" if note else "")


def _command_sections(spec: ModelSpec, actions: Mapping[str, ActionBinding]) -> Iterator[str]:
    commands = {name: binding for name, binding in actions.items() if isinstance(binding, tuple)}
    locate = commands["identify"]
    yield (
        "This model predates MIoT, so it has no `siid`, `piid` or `aiid`: it takes named "
        "commands, sent with `send`."
    )
    yield _python(
        _COMMAND_EXAMPLE.format(
            status=spec.property_mapping["status"],
            method=locate[0]["method"],
            params=json.dumps(locate[0].get("params", [])),
        )
    )
    yield "## Properties"
    yield "Each one is a field of the reply to a command."
    yield table(
        ("Property", "Command", "Field", "Written with", "Value"),
        (
            (
                label(name),
                code(binding["method"]),
                _reply_field(binding),
                code(binding["setter"]) if "setter" in binding else "",
                property_note(spec, name, binding),
            )
            for name, binding in _distinct_fields(spec.property_mapping).items()
        ),
    )
    yield "## Actions"
    yield table(
        ("Action", "Commands, in order"),
        (
            (label(name), ", then ".join(_command(command) for command in binding))
            for name, binding in commands.items()
        ),
    )


def _distinct_fields(mapping: Mapping[str, Binding]) -> Mapping[str, Binding]:
    """Keep the first of the properties that read the same field of a reply."""
    distinct: dict[tuple[str | int, str | int], tuple[str, Binding]] = {}
    for name, binding in mapping.items():
        distinct.setdefault((binding["method"], binding["key"]), (name, binding))

    return dict(distinct.values())


def _reply_field(binding: Binding) -> str:
    if "index" not in binding:
        return code(binding["key"])

    return f"{code(binding['key'])}, or item {binding['index']} when the reply is a list"


def _command(command: Command) -> str:
    params = command.get("params")

    return code(f"{command['method']} {json.dumps(params)}" if params else str(command["method"]))


def _python(source: str) -> str:
    return f"```python\n{source}\n```"
