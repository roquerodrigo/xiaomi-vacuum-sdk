"""Tests of the generated pages of the vacuum models."""

from __future__ import annotations

import sys
from dataclasses import replace

import pytest
from scripts.model_pages.__main__ import main
from scripts.model_pages.index_page import index_page
from scripts.model_pages.model_page import model_page
from scripts.model_pages.model_pages_error import ModelPagesError
from scripts.model_pages.spec_loader import load_model_specs

from model_specs import COMMAND_SPEC, MIOT_SPEC, UnknownFlow

SPEC_MODULE = """
from dataclasses import dataclass, field

from homeassistant.components.vacuum.const import VacuumActivity

from ..const import LOGGER

IDLE = VacuumActivity.IDLE


@dataclass
class Actions:
    identify: dict


@dataclass
class Spec:
    model: str = "xiaomi.vacuum.test1"
    name: str = "Test Vacuum"
    property_mapping: dict = field(
        default_factory=lambda: {
            "status": {"siid": 20, "piid": 1},
            "battery_level": {"siid": 30, "piid": 1},
        }
    )
    actions: Actions = field(default_factory=lambda: Actions({"siid": 60, "aiid": 1}))
    status: dict = field(default_factory=lambda: {1: "idle"})
    room_cleaning: None = None


MODELS = {"xiaomi.vacuum.test1": Spec()}
"""


@pytest.fixture
def checkout(tmp_path, monkeypatch):
    for name in list(sys.modules):
        if name.split(".")[0] in {"homeassistant", "xiaomi_vacuum"}:
            monkeypatch.delitem(sys.modules, name)

    package = tmp_path / "custom_components" / "xiaomi_vacuum"
    (package / "spec").mkdir(parents=True)
    (package / "__init__.py").write_text("raise RuntimeError('the integration was imported')")
    (package / "const.py").write_text("LOGGER = None")
    (package / "spec" / "__init__.py").write_text(SPEC_MODULE)

    yield tmp_path

    for name in list(sys.modules):
        if name.split(".")[0] in {"homeassistant", "xiaomi_vacuum"}:
            del sys.modules[name]


@pytest.mark.parametrize(
    "row",
    [
        "| Status | `20` | `1` | See [Status codes](#status-codes) |",
        "| Battery level | `30` | `1` | Percent |",
        "| Charging state | `30` | `2` | `1` charging, `2` not charging |",
        "| Fan speed | `20` | `3` | `1` silent, `2` full speed |",
        "| Child lock | `50` | `1` | `True` or `False` |",
        "| Carpet boost | `50` | `2` | `0` or `1` |",
        "| Brand new property | `50` | `3` |  |",
        "| Start sweep | `20` | `1` |  |",
        "| Remote control | `20` | `8` | piid 13: `1` press up, `2` lift up |",
        '| Clean rooms | `20` | `9` | piid 14: the room ids in one string, such as `"1,3"` |',
    ],
)
def test_miot_page_lists_each_address_with_its_values(row):
    assert row in model_page(MIOT_SPEC).splitlines()


def test_miot_page_says_which_bits_a_packed_property_owns():
    page = model_page(MIOT_SPEC)

    assert "`0` sweep, `1` mop. Only the bits `0x03` of the value" in page


def test_miot_page_leaves_out_the_actions_the_model_lacks():
    assert "Start mop" not in model_page(MIOT_SPEC)


def test_miot_page_example_uses_the_addresses_of_the_model():
    page = model_page(MIOT_SPEC)

    assert '"status": PropertyAddress(siid=20, piid=1)' in page
    assert "ActionAddress(siid=60, aiid=1)" in page


def test_status_codes_are_in_numerical_order():
    page = model_page(MIOT_SPEC)

    assert page.endswith("| `1` | Idle |\n| `2` | Go charging |\n")


def test_room_cleaning_flow_without_a_description_still_lists_its_address():
    spec = replace(MIOT_SPEC, room_cleaning=UnknownFlow({"siid": 20, "aiid": 10}))

    assert "| Sweep everything | `20` | `10` |  |" in model_page(spec)


@pytest.mark.parametrize(
    "row",
    [
        "| Fan speed | `read_state` | `fan` | `write_fan` | `40` silent |",
        "| Filter life | `read_parts` | `filter` |  | Seconds of use, out of 10 hours |",
        "| Total clean count | `read_total` | `count`, or item 2 when the reply is a list |  |  |",
        "| Total clean time | `read_total` | `time` |  | Divide by 60 for minutes |",
        "| Total clean area | `read_total` | `area` |  | Divide by 1,000,000 for square meters |",
        "| Start sweep | `halt`, then `go` |",
        '| Locate | `beep ["loud"]` |',
    ],
)
def test_command_page_lists_commands_instead_of_addresses(row):
    page = model_page(COMMAND_SPEC)

    assert row in page.splitlines()
    assert "siid=" not in page


def test_command_page_lists_a_shared_reply_field_once():
    assert "Filter time left" not in model_page(COMMAND_SPEC)


def test_index_links_to_the_page_of_every_model():
    index = index_page([MIOT_SPEC, COMMAND_SPEC])

    assert "| [Test Vacuum](test1.md) | `xiaomi.vacuum.test1` |" in index
    assert "| [Old Test Vacuum](testbrand-v9.md) | `testbrand.vacuum.v9` |" in index


def test_loader_reads_the_specs_without_importing_the_integration(checkout):
    specs = load_model_specs(checkout)

    assert specs["xiaomi.vacuum.test1"].name == "Test Vacuum"


@pytest.mark.parametrize(
    ("source", "message"),
    [
        ("MODELS = {}", "registry is empty"),
        ("", "MODELS"),
        ("import not_installed", "not_installed"),
        ("def", "invalid syntax|expected"),
    ],
)
def test_loader_reports_specs_it_cannot_read(checkout, source, message):
    (checkout / "custom_components" / "xiaomi_vacuum" / "spec" / "__init__.py").write_text(source)

    with pytest.raises(ModelPagesError, match=message):
        load_model_specs(checkout)


def test_main_writes_the_pages_and_removes_the_ones_of_dropped_models(checkout, tmp_path):
    output = tmp_path / "models"
    output.mkdir()
    (output / "dropped.md").write_text("old")

    exit_code = main([str(checkout), "--output", str(output)])

    assert exit_code == 0
    assert sorted(page.name for page in output.iterdir()) == ["index.md", "test1.md"]


def test_main_keeps_the_pages_when_the_checkout_is_wrong(tmp_path, capsys):
    output = tmp_path / "models"
    output.mkdir()
    (output / "test1.md").write_text("old")

    exit_code = main([str(tmp_path / "missing"), "--output", str(output)])

    assert exit_code == 1
    assert "no spec package" in capsys.readouterr().err
    assert (output / "test1.md").read_text() == "old"
