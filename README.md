# network-config-automation

[![CI](https://github.com/MedhatSedhom/network-config-automation/actions/workflows/ci.yml/badge.svg)](https://github.com/MedhatSedhom/network-config-automation/actions/workflows/ci.yml)

A small **network automation** toolkit, built the way network teams do infrastructure-as-code:
a **YAML source of truth** feeds **Jinja2 templates** that generate Cisco IOS-style router and switch
configs. The toolkit then checks every config against **compliance rules** and **diffs** it against
the saved running config to catch drift. The same templates also run from an **Ansible playbook**,
and **GitHub Actions** CI tests everything on each push.

> All devices, hostnames and IP addresses are fictional (RFC 5737 documentation ranges and private
> space). The tool never connects to real equipment.

## What this shows

| Skill | Where |
|---|---|
| Python for network automation | `netauto/` package and `netauto` CLI |
| Jinja2 config templating | `netauto/templates/ios_router.j2`, `ios_switch.j2` |
| YAML source of truth with validation | `inventory/devices.yml`, `netauto/inventory.py` |
| Security and compliance as code | `inventory/compliance.yml`, `netauto/compliance.py` |
| Config drift detection | `netauto/diff.py`, `running/` |
| Ansible | `ansible/render_configs.yml` with custom filter plugins |
| Routing and switching | OSPF, VLANs, trunks and access ports, rapid-PVST, SSH-only VTY |
| Testing and CI/CD | 18 Pytest tests, Ruff lint, GitHub Actions matrix |

## Lab topology

```
           OSPF area 0 (10.0.12.0/30)
 yvr-core-rtr01 ─────────────────── yvr-core-rtr02
       │ 10.10.0.0/24                     │ 10.20.0.0/24
 yvr-acc-sw01                       yvr-acc-sw02
 VLAN 10 USERS / 20 VOICE / 99 MGMT VLAN 10 USERS / 99 MGMT
```

## Quick start

```bash
python -m venv .venv
source .venv/bin/activate        # Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -e ".[dev]"

netauto render -o build          # write build/<hostname>.cfg for every device
netauto check                    # run compliance rules (exit code 1 on findings)
netauto diff                     # compare intended vs running configs
netauto diff --fail-on-drift     # exit code 2 if any device drifted (good for CI gates)
pytest -v
```

### Sample drift report

`running/yvr-core-rtr01.cfg` has drift on purpose, so you can see what the diff catches:

```diff
DRIFT yvr-core-rtr01
 ntp server 192.0.2.10
+ntp server 192.0.2.11
 interface GigabitEthernet0/2
- description TEMP-vendor-test
+ description Unused
 line vty 0 4
- transport input telnet ssh
+ transport input ssh
OK    yvr-core-rtr02
OK    yvr-acc-sw01
SKIP yvr-acc-sw02: no running config at running/yvr-acc-sw02.cfg
```

### Compliance rules

Rules are plain YAML with regex `must_contain` and `must_not_contain` checks, a severity, and an
optional `roles` scope:

```yaml
- name: ssh-only-vty
  must_contain: ['^ transport input ssh$']
  must_not_contain: ['transport input (telnet|all)']
- name: rapid-pvst
  roles: [switch]
  must_contain: ['^spanning-tree mode rapid-pvst$']
```

Built-in rules cover SSH-only management, no HTTP server, NTP, syslog, password encryption, login
banner, no plaintext passwords, rapid-PVST on switches and OSPF on routers.

## Ansible

```bash
pip install ansible-core
ansible-playbook -i ansible/inventory.yml ansible/render_configs.yml
```

The playbook runs on localhost, renders `build/ansible/<hostname>.cfg` with the same templates
(custom filters in `ansible/filter_plugins/`), and then runs the compliance gate.

## Project layout

```
netauto/            Python package: inventory, render, compliance, diff, cli
netauto/templates/  Jinja2 templates per platform and role
inventory/          devices.yml (source of truth), compliance.yml (rules)
running/            sample running-config snapshots
ansible/            playbook, local inventory, filter plugins
tests/              Pytest suite
.github/workflows/  CI: lint, tests, compliance gate, drift report, Ansible run
```

## Next steps

- Pull live running configs with Netmiko or NAPALM (read-only) instead of snapshots
- Add NX-OS and Junos templates
- Push approved changes through a review step in CI
