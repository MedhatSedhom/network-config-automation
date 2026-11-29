"""Simple, declarative compliance checks against rendered configs."""
from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml


@dataclass
class Finding:
    hostname: str
    rule: str
    message: str
    severity: str = "high"

    def __str__(self) -> str:
        return f"[{self.severity.upper()}] {self.hostname}: {self.rule} - {self.message}"


def load_rules(path: str | Path) -> list[dict[str, Any]]:
    return yaml.safe_load(Path(path).read_text(encoding="utf-8"))["rules"]


def _applies(rule: dict[str, Any], role: str | None) -> bool:
    roles = rule.get("roles")
    return roles is None or role in roles


def check_config(hostname: str, config: str, rules: list[dict[str, Any]], role: str | None = None) -> list[Finding]:
    findings: list[Finding] = []
    for rule in rules:
        if not _applies(rule, role):
            continue
        sev = rule.get("severity", "high")
        for pattern in rule.get("must_contain", []):
            if not re.search(pattern, config, re.MULTILINE):
                findings.append(Finding(hostname, rule["name"], f"missing line matching '{pattern}'", sev))
        for pattern in rule.get("must_not_contain", []):
            match = re.search(pattern, config, re.MULTILINE)
            if match:
                findings.append(Finding(hostname, rule["name"], f"forbidden line found: '{match.group(0).strip()}'", sev))
    return findings
