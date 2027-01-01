"""Loads the model specs out of an ha-xiaomi-vacuum checkout."""

from __future__ import annotations

import importlib
import sys
from enum import StrEnum
from types import ModuleType
from typing import TYPE_CHECKING

from scripts.model_pages.model_pages_error import ModelPagesError

if TYPE_CHECKING:
    from collections.abc import Mapping
    from pathlib import Path

    from scripts.model_pages.model_spec import ModelSpec

_PACKAGE = "xiaomi_vacuum"
_ACTIVITY_MODULE = "homeassistant.components.vacuum.const"


class _VacuumActivity(StrEnum):
    """Stands in for the only Home Assistant name the specs use."""

    CLEANING = "cleaning"
    DOCKED = "docked"
    IDLE = "idle"
    PAUSED = "paused"
    RETURNING = "returning"
    ERROR = "error"


def load_model_specs(checkout: Path) -> Mapping[str, ModelSpec]:
    """Return the specs by model id, without needing Home Assistant installed."""
    package_directory = checkout / "custom_components" / _PACKAGE
    if not (package_directory / "spec").is_dir():
        raise ModelPagesError(f"Failed to load model specs: no spec package in {package_directory}")

    _register_stand_ins(package_directory)
    try:
        specs: Mapping[str, ModelSpec] = importlib.import_module(f"{_PACKAGE}.spec").MODELS
    except (ImportError, AttributeError, NameError, SyntaxError) as error:
        raise ModelPagesError(f"Failed to load model specs: {error}") from error

    if not specs:
        raise ModelPagesError("Failed to load model specs: the registry is empty")

    return specs


def _register_stand_ins(package_directory: Path) -> None:
    # An empty parent package skips the integration's __init__, which imports
    # all of Home Assistant.
    package = ModuleType(_PACKAGE)
    package.__path__ = [str(package_directory)]
    sys.modules[_PACKAGE] = package

    parts = _ACTIVITY_MODULE.split(".")
    for depth in range(1, len(parts) + 1):
        name = ".".join(parts[:depth])
        module = ModuleType(name)
        module.__path__ = []
        sys.modules[name] = module

    vars(sys.modules[_ACTIVITY_MODULE])["VacuumActivity"] = _VacuumActivity
