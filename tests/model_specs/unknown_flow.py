"""Room cleaning flow the pages know nothing about."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class UnknownFlow:
    sweep_everything: dict
