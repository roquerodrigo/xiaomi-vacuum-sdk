"""The part of an ha-xiaomi-vacuum model spec that the pages read."""

from __future__ import annotations

from typing import TYPE_CHECKING, Protocol

if TYPE_CHECKING:
    from collections.abc import Mapping

    from _typeshed import DataclassInstance

type Binding = Mapping[str, bool | int | str]
"""Where a property or a MIoT action sits on the device."""

type Command = Mapping[str, str | list[str | int]]
"""One named command of a model that predates MIoT: ``method`` and ``params``."""

type ActionBinding = Binding | tuple[Command, ...]
"""A MIoT address, or the commands that perform the action one after the other."""


class ModelSpec(Protocol):
    """One vacuum model; its value tables are read by name, see ``VALUE_TABLES``."""

    @property
    def model(self) -> str: ...

    @property
    def name(self) -> str: ...

    @property
    def property_mapping(self) -> Mapping[str, Binding]: ...

    @property
    def actions(self) -> DataclassInstance: ...

    @property
    def status(self) -> Mapping[int, str]: ...

    @property
    def room_cleaning(self) -> DataclassInstance | None: ...
