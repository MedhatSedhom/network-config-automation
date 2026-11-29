"""Load and validate the YAML source of truth."""
from __future__ import annotations

import ipaddress
from pathlib import Path
from typing import Any

import yaml

REQUIRED_DEVICE_KEYS = {"hostname", "role", "platform", "mgmt_ip"}
VALID_ROLES = {"router", "switch"}


class InventoryError(ValueError):
    """Raised when the inventory is malformed."""


def load_inventory(path: str | Path) -> dict[str, Any]:
    data = yaml.safe_load(Path(path).read_text(encoding="utf-8")) or {}
    validate_inventory(data)
    return data


def validate_inventory(data: dict[str, Any]) -> None:
    devices = data.get("devices")
    if not isinstance(devices, list) or not devices:
        raise InventoryError("inventory must contain a non-empty 'devices' list")
    seen: set[str] = set()
    for dev in devices:
        missing = REQUIRED_DEVICE_KEYS - dev.keys()
        if missing:
            raise InventoryError(f"device {dev.get('hostname', '?')} missing keys: {sorted(missing)}")
        name = dev["hostname"]
        if name in seen:
            raise InventoryError(f"duplicate hostname: {name}")
        seen.add(name)
        if dev["role"] not in VALID_ROLES:
            raise InventoryError(f"{name}: role must be one of {sorted(VALID_ROLES)}")
        try:
            ipaddress.ip_address(dev["mgmt_ip"])
        except ValueError as exc:
            raise InventoryError(f"{name}: invalid mgmt_ip {dev['mgmt_ip']}") from exc
        for intf in dev.get("interfaces", []):
            if "ip" in intf:
                try:
                    ipaddress.ip_interface(intf["ip"])
                except ValueError as exc:
                    raise InventoryError(f"{name} {intf.get('name')}: invalid ip {intf['ip']}") from exc


def device_context(data: dict[str, Any], dev: dict[str, Any]) -> dict[str, Any]:
    """Merge global defaults with per-device values (device wins)."""
    ctx = dict(data.get("defaults", {}))
    ctx.update(dev)
    return ctx
