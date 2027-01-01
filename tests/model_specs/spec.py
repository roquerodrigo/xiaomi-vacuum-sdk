"""Spec of an invented model."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .actions import Actions
    from .direct_room_sweep import DirectRoomSweep
    from .unknown_flow import UnknownFlow


@dataclass(frozen=True)
class Spec:
    model: str
    name: str
    property_mapping: dict
    actions: Actions
    status: dict
    fan_speeds: dict = field(default_factory=dict)
    sweep_mop_types: dict = field(default_factory=dict)
    charging_state_slugs: dict = field(default_factory=dict)
    remote_buttons: dict = field(default_factory=dict)
    room_cleaning: DirectRoomSweep | UnknownFlow | None = None
