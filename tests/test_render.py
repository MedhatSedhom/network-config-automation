from netauto.inventory import load_inventory
from netauto.render import render_all, render_device


def _dev(data, name):
    return next(d for d in data["devices"] if d["hostname"] == name)


def test_router_render():
    data = load_inventory("inventory/devices.yml")
    cfg = render_device(data, _dev(data, "yvr-core-rtr01"))
    assert "hostname yvr-core-rtr01" in cfg
    assert " ip address 10.0.12.1 255.255.255.252" in cfg
    assert " network 10.0.12.0 0.0.0.3 area 0" in cfg
    assert " router-id 10.255.0.1" in cfg
    # shutdown interface is rendered as shutdown
    assert "description Unused\n shutdown" in cfg


def test_switch_render():
    data = load_inventory("inventory/devices.yml")
    cfg = render_device(data, _dev(data, "yvr-acc-sw01"))
    assert "vlan 20\n name VOICE" in cfg
    assert "switchport trunk allowed vlan 10,20,99" in cfg
    assert "switchport access vlan 10" in cfg


def test_render_all_writes_files(tmp_path):
    data = load_inventory("inventory/devices.yml")
    paths = render_all(data, tmp_path)
    assert {p.name for p in paths} == {f"{d['hostname']}.cfg" for d in data["devices"]}
