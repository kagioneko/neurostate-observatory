from __future__ import annotations

from typing import Any

from .event import TraceEvent
from .snapshot import diff_snapshots
from .summary import summarize_trace


def render_markdown_report(events: list[TraceEvent]) -> str:
    summary = summarize_trace(events)
    trace_id = summary["trace_id"] or "unknown"
    lines = [
        f"# Trace Report: {trace_id}",
        "",
        "## Summary",
        "",
        f"- Events: {summary['events']}",
        f"- SGE pulls: {summary['sge_pulls']}",
        f"- EAP packets: {summary['eap_packets']}",
        f"- State events: {summary['state_events']}",
        f"- Causal tags: {summary['causal_tags']}",
    ]

    top_gravity = summary.get("top_gravity")
    if top_gravity:
        lines.append(
            f"- Top gravity: {top_gravity.get('ctx')} "
            f"Fg={top_gravity.get('gravity')}"
        )

    input_event = _first_event(events, "OBS.IN")
    output_event = _first_event(events, "OBS.OUT")
    if input_event or output_event:
        lines.extend(["", "## Input / Output", ""])
        if input_event:
            lines.extend(["**Input**", "", _quote(input_event.payload.get("text", "")), ""])
        if output_event:
            lines.extend(["**Output**", "", _quote(output_event.payload.get("text", "")), ""])

    before = _state_for(events, "NST.BEFORE")
    after = _state_for(events, "NST.AFTER")
    state_events = [event for event in events if event.event_type.startswith("NST.")]
    if state_events:
        lines.extend(["", "## Neurostate", ""])
        if before:
            lines.extend(["**Before**", "", _kv_block(before), ""])
        if after:
            lines.extend(["**After**", "", _kv_block(after), ""])
        if before and after:
            lines.extend(["**Delta**", "", _delta_block(diff_snapshots(before, after)), ""])

    sge_events = [event for event in events if event.event_type == "SGE.PULL"]
    if sge_events:
        lines.extend(["", "## Memory Gravity", ""])
        lines.append("| Rank | Context | Gravity | Distance | Mass | Text |")
        lines.append("| ---: | --- | ---: | ---: | ---: | --- |")
        for index, event in enumerate(sge_events, start=1):
            payload = event.payload
            rank = payload.get("rank") or index
            lines.append(
                f"| {rank} | {payload.get('ctx', '')} | "
                f"{_fmt(payload.get('gravity'))} | {_fmt(payload.get('distance'))} | "
                f"{_fmt(payload.get('mass'))} | {_escape_table(payload.get('text', ''))} |"
            )

    packet_events = [event for event in events if event.event_type == "EAP.PACKET"]
    if packet_events:
        lines.extend(["", "## EAP Packets", ""])
        for event in packet_events:
            lines.extend(["```text", str(event.payload.get("raw", "")), "```", ""])

    cause_events = [event for event in events if event.event_type == "OBS.CAUSE"]
    if cause_events:
        lines.extend(["", "## Causal Tags", ""])
        lines.append("| Target | Sources | Confidence | Note |")
        lines.append("| --- | --- | ---: | --- |")
        for event in cause_events:
            payload = event.payload
            sources = ", ".join(str(source) for source in payload.get("sources", []))
            lines.append(
                f"| {_escape_table(payload.get('target', ''))} | "
                f"{_escape_table(sources)} | {_fmt(payload.get('confidence'))} | "
                f"{_escape_table(payload.get('note', ''))} |"
            )

    if events:
        lines.extend(["", "## Timeline", ""])
        lines.append("| Time | Agent | Event | Payload |")
        lines.append("| --- | --- | --- | --- |")
        for event in events:
            lines.append(
                f"| {event.timestamp} | {event.agent_id or ''} | "
                f"{event.event_type} | `{_compact_payload(event.payload)}` |"
            )

    return "\n".join(lines).rstrip() + "\n"


def _first_event(events: list[TraceEvent], event_type: str) -> TraceEvent | None:
    for event in events:
        if event.event_type == event_type:
            return event
    return None


def _state_for(events: list[TraceEvent], event_type: str) -> dict[str, Any]:
    event = _first_event(events, event_type)
    if not event:
        return {}
    state = event.payload.get("state")
    return state if isinstance(state, dict) else {}


def _quote(text: object) -> str:
    if text is None:
        return "> "
    return "\n".join(f"> {line}" for line in str(text).splitlines())


def _kv_block(values: dict[str, Any]) -> str:
    return "\n".join(f"- `{key}`: `{value}`" for key, value in sorted(values.items()))


def _delta_block(delta: dict[str, Any]) -> str:
    lines = []
    for key, value in sorted(delta.items()):
        if isinstance(value, dict) and "delta" in value:
            lines.append(
                f"- `{key}`: `{value['before']}` -> `{value['after']}` "
                f"(`{value['delta']:+}`)"
            )
        elif isinstance(value, dict):
            lines.append(f"- `{key}`: `{value.get('before')}` -> `{value.get('after')}`")
    return "\n".join(lines)


def _fmt(value: object) -> str:
    if isinstance(value, float):
        return f"{value:.4g}"
    if value is None:
        return ""
    return str(value)


def _escape_table(value: object) -> str:
    return str(value).replace("|", "\\|").replace("\n", " ")


def _compact_payload(payload: dict[str, Any]) -> str:
    parts = []
    for key, value in sorted(payload.items()):
        parts.append(f"{key}={value}")
    return _escape_table(" ".join(parts))
