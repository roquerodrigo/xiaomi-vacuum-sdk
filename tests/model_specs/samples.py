"""One invented model of each protocol."""

from __future__ import annotations

from .actions import Actions
from .direct_room_sweep import DirectRoomSweep
from .spec import Spec

MIOT_SPEC = Spec(
    model="xiaomi.vacuum.test1",
    name="Test Vacuum",
    property_mapping={
        "status": {"siid": 20, "piid": 1},
        "battery_level": {"siid": 30, "piid": 1},
        "charging_state": {"siid": 30, "piid": 2},
        "fan_speed": {"siid": 20, "piid": 3},
        "sweep_mop_type": {"siid": 20, "piid": 4, "mask": 0x03},
        "child_lock": {"siid": 50, "piid": 1, "boolean": True},
        "carpet_boost": {"siid": 50, "piid": 2},
        "brand_new_property": {"siid": 50, "piid": 3},
    },
    actions=Actions(
        start_sweep={"siid": 20, "aiid": 1},
        identify={"siid": 60, "aiid": 1},
        start_zone_sweep={"siid": 20, "aiid": 7, "in_piid": 12},
        remote_control={"siid": 20, "aiid": 8, "in_piid": 13},
    ),
    status={2: "go_charging", 1: "idle"},
    fan_speeds={"silent": 1, "full_speed": 2},
    sweep_mop_types={"sweep": 0, "mop": 1},
    charging_state_slugs={1: "charging", 2: "not_charging"},
    remote_buttons={"press_up": 1, "lift_up": 2},
    room_cleaning=DirectRoomSweep({"siid": 20, "aiid": 9, "in_piid": 14}),
)

COMMAND_SPEC = Spec(
    model="testbrand.vacuum.v9",
    name="Old Test Vacuum",
    property_mapping={
        "status": {"method": "read_state", "key": "state"},
        "fan_speed": {"method": "read_state", "key": "fan", "setter": "write_fan"},
        "filter_life": {"method": "read_parts", "key": "filter", "lifetime": 36_000},
        "filter_time_left": {"method": "read_parts", "key": "filter", "lifetime": 36_000},
        "total_clean_time": {"method": "read_total", "key": "time", "divisor": 60},
        "total_clean_count": {"method": "read_total", "key": "count", "index": 2},
        "total_clean_area": {"method": "read_total", "key": "area", "divisor": 1_000_000},
    },
    actions=Actions(
        start_sweep=({"method": "halt"}, {"method": "go"}),
        identify=({"method": "beep", "params": ["loud"]},),
    ),
    status={3: "idle"},
    fan_speeds={"silent": 40},
)
