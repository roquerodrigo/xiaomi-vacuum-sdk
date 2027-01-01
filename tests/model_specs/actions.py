"""Actions of an invented model."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Actions:
    start_sweep: dict | tuple
    identify: dict | tuple
    start_zone_sweep: dict | None = None
    remote_control: dict | None = None
    start_mop: dict | None = None
