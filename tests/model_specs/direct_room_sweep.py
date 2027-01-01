"""Room cleaning flow the pages know."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class DirectRoomSweep:
    action: dict
