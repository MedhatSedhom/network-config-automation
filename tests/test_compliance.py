from netauto.compliance import check_config, load_rules

RULES = load_rules("inventory/compliance.yml")

GOOD = """service password-encryption
no ip http server
no ip http secure-server
ntp server 192.0.2.10
logging host 192.0.2.20
banner motd ^hi^
router ospf 10
line vty 0 4
 transport input ssh
"""


def test_good_router_passes():
    assert check_config("r1", GOOD, RULES, role="router") == []


def test_telnet_and_plaintext_flagged():
    bad = GOOD.replace(" transport input ssh", " transport input telnet") + "username admin password 0 cisco\n"
    names = {f.rule for f in check_config("r1", bad, RULES, role="router")}
    assert {"ssh-only-vty", "no-plaintext-passwords"} <= names


def test_role_scoped_rule():
    # rapid-pvst applies only to switches
    assert check_config("r1", GOOD, RULES, role="router") == []
    names = {f.rule for f in check_config("s1", GOOD, RULES, role="switch")}
    assert "rapid-pvst" in names
