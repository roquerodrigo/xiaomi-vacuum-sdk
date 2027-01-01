"""What the value of each property means."""

from __future__ import annotations

from typing import TYPE_CHECKING

from scripts.model_pages.markdown import code

if TYPE_CHECKING:
    from collections.abc import Mapping

    from scripts.model_pages.model_spec import Binding, ModelSpec

#: Field of the spec holding the codes of each property.
VALUE_TABLES: Mapping[str, str] = {
    "fan_speed": "fan_speeds",
    "sweep_mop_type": "sweep_mop_types",
    "clean_times": "clean_times",
    "mop_water_level": "mop_water_levels",
    "charging_state": "charging_state_slugs",
    "sweep_route": "sweep_routes",
    "obstacle_avoidance_strategy": "obstacle_avoidances",
    "mop_wash_frequency": "mop_wash_frequencies",
    "mop_wash_area_interval": "mop_wash_area_intervals",
    "mop_drying_time": "mop_drying_times",
    "mop_wash_water_mode": "mop_wash_water_modes",
    "mop_wash_temperature": "mop_wash_temperatures",
    "dust_collection_frequency": "dust_collection_frequencies",
    "carpet_cleaning_method": "carpet_cleaning_methods",
}

_HOURS_LEFT = "Hours left"
_PERCENT_LEFT = "Percent left"
_SECONDS_PER_HOUR = 3600
_SECONDS_PER_MINUTE = 60

#: Meanings every model shares, whatever its protocol.
_COMMON_MEANINGS: Mapping[str, str] = {
    "status": "See [Status codes](#status-codes)",
    "battery_level": "Percent",
    "fault": "`0` when there is no fault",
}

_COMMAND_MEANINGS: Mapping[str, str] = {
    **_COMMON_MEANINGS,
    "cleaning_time": "Seconds",
}

_MIOT_MEANINGS: Mapping[str, str] = {
    **_COMMON_MEANINGS,
    "fault_ids": 'JSON, `{"fault": [<codes>]}`; `[0]` or an empty list when there is no fault',
    "mop_status": "Whether the mop pad is attached",
    "room_information": "JSON with the rooms and their ids",
    "station_status": "JSON with what the dock is doing",
    "task_status": "`0` when no job is open",
    "map_obj_name": "Where the current map is in the Xiaomi cloud",
    "main_brush_life": _PERCENT_LEFT,
    "side_brush_life": _PERCENT_LEFT,
    "filter_life": _PERCENT_LEFT,
    "mop_life": _PERCENT_LEFT,
    "main_brush_time_left": _HOURS_LEFT,
    "side_brush_time_left": _HOURS_LEFT,
    "filter_time_left": _HOURS_LEFT,
    "mop_time_left": _HOURS_LEFT,
    "drying_time_left": "Minutes left",
    "total_clean_time": "Minutes",
    "total_clean_count": "Number of cleanings",
    "total_clean_area": "Square meters",
    "mop_wash_time_interval": "Minutes",
    "volume": "`0` to `100`",
    "user_define_sweep_config": "JSON with the custom cleanings saved in the app; read it alone",
}


_SWITCHES = frozenset(
    {
        "auto_dust_collection",
        "auto_mop_drying",
        "carpet_boost",
        "child_lock",
        "do_not_disturb",
        "mop_wash",
        "resume_after_charge",
    }
)


def property_note(spec: ModelSpec, name: str, binding: Binding) -> str:
    """Describe the value a property reads as, empty when nothing is known."""
    if "method" in binding:
        parts = [_codes(spec, name) or _COMMAND_MEANINGS.get(name, ""), _raw_unit(binding)]
    else:
        parts = [
            _codes(spec, name) or _MIOT_MEANINGS.get(name, ""),
            _switch(name, binding),
            _mask(binding),
        ]

    return ". ".join(part for part in parts if part)


def code_list(codes: Mapping[str, int] | Mapping[int, str]) -> str:
    """Return ``1`` silent, ``2`` basic... whichever side of the table has the code."""
    return ", ".join(
        f"{code(key)} {_words(value)}" if isinstance(key, int) else f"{code(value)} {_words(key)}"
        for key, value in codes.items()
    )


def _words(slug: str | int) -> str:
    return str(slug).replace("_", " ")


def _codes(spec: ModelSpec, name: str) -> str:
    field = VALUE_TABLES.get(name)
    if field is None:
        return ""

    codes: Mapping[str, int] | Mapping[int, str] = getattr(spec, field)

    return code_list(codes)


def _switch(name: str, binding: Binding) -> str:
    if name not in _SWITCHES:
        return ""

    return "`True` or `False`" if binding.get("boolean") else "`0` or `1`"


def _mask(binding: Binding) -> str:
    mask = binding.get("mask")
    if not isinstance(mask, int):
        return ""

    return f"Only the bits `{mask:#04x}` of the value; write the others back as they were"


def _raw_unit(binding: Binding) -> str:
    lifetime = binding.get("lifetime")
    if isinstance(lifetime, int):
        return f"Seconds of use, out of {lifetime // _SECONDS_PER_HOUR} hours"

    divisor = binding.get("divisor")
    if isinstance(divisor, int):
        unit = "minutes" if divisor == _SECONDS_PER_MINUTE else "square meters"

        return f"Divide by {divisor:,} for {unit}"

    return ""
