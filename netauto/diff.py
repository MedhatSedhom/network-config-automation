"""Compare intended (rendered) config with a saved running config."""
from __future__ import annotations

import difflib


def _normalise(text: str) -> list[str]:
    lines = []
    for line in text.splitlines():
        stripped = line.rstrip()
        if not stripped or stripped.lstrip().startswith("!"):
            continue
        lines.append(stripped)
    return lines


def config_diff(running: str, intended: str, hostname: str = "device") -> str:
    return "\n".join(
        difflib.unified_diff(
            _normalise(running),
            _normalise(intended),
            fromfile=f"{hostname}/running",
            tofile=f"{hostname}/intended",
            lineterm="",
        )
    )


def has_drift(running: str, intended: str) -> bool:
    return _normalise(running) != _normalise(intended)
