"""Render device configs from Jinja2 templates."""
from __future__ import annotations

import ipaddress
from pathlib import Path
from typing import Any

from jinja2 import Environment, FileSystemLoader, StrictUndefined

from .inventory import device_context

TEMPLATE_DIR = Path(__file__).parent / "templates"


def _ip_only(value: str) -> str:
    return str(ipaddress.ip_interface(value).ip)


def _netmask(value: str) -> str:
    return str(ipaddress.ip_interface(value).netmask)


def _wildcard(value: str) -> str:
    return str(ipaddress.ip_interface(value).hostmask)


def _network(value: str) -> str:
    return str(ipaddress.ip_interface(value).network.network_address)


def build_env(template_dir: Path = TEMPLATE_DIR) -> Environment:
    env = Environment(
        loader=FileSystemLoader(str(template_dir)),
        undefined=StrictUndefined,
        trim_blocks=True,
        lstrip_blocks=True,
        keep_trailing_newline=True,
    )
    env.filters.update(ip_only=_ip_only, netmask=_netmask, wildcard=_wildcard, network=_network)
    return env


def render_device(data: dict[str, Any], dev: dict[str, Any], env: Environment | None = None) -> str:
    env = env or build_env()
    template = env.get_template(f"{dev['platform']}_{dev['role']}.j2")
    return template.render(**device_context(data, dev))


def render_all(data: dict[str, Any], out_dir: str | Path) -> list[Path]:
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    env = build_env()
    written = []
    for dev in data["devices"]:
        path = out / f"{dev['hostname']}.cfg"
        path.write_text(render_device(data, dev, env), encoding="utf-8")
        written.append(path)
    return written
