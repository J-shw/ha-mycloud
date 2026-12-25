"""Regression test: volume size sensors must have per-NAS unique IDs.

Home Assistant is stubbed out so this runs with only pytest installed.
"""
import importlib
import sys
import types
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


def _stub_modules():
    def mod(name, **attrs):
        m = types.ModuleType(name)
        m.__dict__.update(attrs)
        sys.modules[name] = m
        return m

    class Base:
        def __init__(self, *args, **kwargs):
            pass

    def distinct():
        return type("Stub", (Base,), {})

    class Enum:
        def __getattr__(self, name):
            return name

    mod("homeassistant")
    mod("homeassistant.components")
    mod(
        "homeassistant.components.sensor",
        SensorEntity=distinct(),
        SensorStateClass=Enum(),
        SensorDeviceClass=Enum(),
    )
    mod("homeassistant.components.binary_sensor", BinarySensorEntity=distinct())
    mod("homeassistant.helpers")
    mod("homeassistant.helpers.entity", DeviceInfo=dict)
    mod(
        "homeassistant.helpers.update_coordinator",
        DataUpdateCoordinator=Base,
        UpdateFailed=Exception,
        CoordinatorEntity=distinct(),
    )
    mod("homeassistant.const", UnitOfTemperature=Enum(), UnitOfInformation=Enum())
    mod("homeassistant.config_entries", ConfigEntry=Base)
    mod("homeassistant.core", HomeAssistant=Base)
    mod("wdnas_client", client=None)

    pkg = types.ModuleType("custom_components")
    pkg.__path__ = [str(Path(__file__).resolve().parents[1] / "custom_components")]
    sys.modules["custom_components"] = pkg
    sub = types.ModuleType("custom_components.mycloud")
    sub.__path__ = [str(pkg.__path__[0] + "/mycloud")]
    sys.modules["custom_components.mycloud"] = sub
    mod("custom_components.mycloud.const", DOMAIN="mycloud")


def test_volume_size_unique_id_differs_between_nas_units():
    _stub_modules()
    sensor = importlib.import_module("custom_components.mycloud.sensor")

    def size_sensor(device_name):
        volume = {"id": "1", "label": "Volume_1", "name": "volume1", "size": "10"}
        volume_name = f"{device_name} {volume['label']}"
        return sensor.MyCloudVolumeSizeSensor(None, {}, volume_name, volume)

    first = size_sensor("NAS One")
    second = size_sensor("NAS Two")
    assert first._attr_unique_id != second._attr_unique_id
