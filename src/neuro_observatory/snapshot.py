from __future__ import annotations

from typing import Any


def diff_snapshots(before: dict[str, Any], after: dict[str, Any]) -> dict[str, Any]:
    keys = sorted(set(before) | set(after))
    delta: dict[str, Any] = {}
    for key in keys:
        old = before.get(key)
        new = after.get(key)
        if old == new:
            continue
        if isinstance(old, (int, float)) and isinstance(new, (int, float)):
            delta[key] = {"before": old, "after": new, "delta": new - old}
        else:
            delta[key] = {"before": old, "after": new}
    return delta

