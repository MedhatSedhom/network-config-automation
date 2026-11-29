import pytest

from netauto.inventory import InventoryError, load_inventory, validate_inventory


def test_sample_inventory_is_valid():
    data = load_inventory("inventory/devices.yml")
    assert len(data["devices"]) == 4


def base_device(**kw):
    dev = {"hostname": "r1", "role": "router", "platform": "ios", "mgmt_ip": "192.0.2.1"}
    dev.update(kw)
    return dev


@pytest.mark.parametrize(
    "devices, message",
    [
        ([], "non-empty"),
        ([{"hostname": "r1"}], "missing keys"),
        ([base_device(), base_device()], "duplicate"),
        ([base_device(role="firewall")], "role"),
        ([base_device(mgmt_ip="300.1.1.1")], "mgmt_ip"),
        ([base_device(interfaces=[{"name": "g0", "ip": "10.0.0.1/40"}])], "invalid ip"),
    ],
)
def test_invalid_inventory(devices, message):
    with pytest.raises(InventoryError, match=message):
        validate_inventory({"devices": devices})
