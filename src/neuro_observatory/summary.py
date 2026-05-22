from __future__ import annotations

from collections import Counter
from typing import Any

from .event import TraceEvent


def summarize_trace(events: list[TraceEvent]) -> dict[str, Any]:
    counter = Counter(event.event_type for event in events)
    sge_events = [event for event in events if event.event_type == "SGE.PULL"]
    packet_events = [event for event in events if event.event_type == "EAP.PACKET"]
    state_events = [event for event in events if event.event_type.startswith("NST.")]
    cause_events = [event for event in events if event.event_type == "OBS.CAUSE"]

    return {
        "trace_id": events[0].trace_id if events else None,
        "events": len(events),
        "event_counts": dict(sorted(counter.items())),
        "sge_pulls": len(sge_events),
        "eap_packets": len(packet_events),
        "state_events": len(state_events),
        "causal_tags": len(cause_events),
        "top_gravity": _top_gravity(sge_events),
    }


def _top_gravity(events: list[TraceEvent]) -> dict[str, Any] | None:
    if not events:
        return None
    top = max(events, key=lambda event: float(event.payload.get("gravity", 0.0)))
    return {
        "ctx": top.payload.get("ctx"),
        "gravity": top.payload.get("gravity"),
        "rank": top.payload.get("rank"),
    }
