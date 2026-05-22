from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Optional

from .event import TraceEvent


@dataclass(frozen=True)
class ReplayPlan:
    trace_id: str
    input_text: Optional[str] = None
    initial_state: dict[str, Any] = field(default_factory=dict)
    selected_contexts: list[dict[str, Any]] = field(default_factory=list)
    packets: list[str] = field(default_factory=list)
    expected_output: Optional[str] = None
    steps: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "trace_id": self.trace_id,
            "input_text": self.input_text,
            "initial_state": self.initial_state,
            "selected_contexts": self.selected_contexts,
            "packets": self.packets,
            "expected_output": self.expected_output,
            "steps": self.steps,
        }


def build_replay_plan(events: list[TraceEvent]) -> ReplayPlan:
    trace_id = events[0].trace_id if events else "unknown"
    input_text = _first_payload_value(events, "OBS.IN", "text")
    expected_output = _first_payload_value(events, "OBS.OUT", "text")
    initial_state = _first_state(events)
    selected_contexts = [
        {
            "ctx": event.payload.get("ctx"),
            "gravity": event.payload.get("gravity"),
            "distance": event.payload.get("distance"),
            "mass": event.payload.get("mass"),
            "rank": event.payload.get("rank"),
            "text": event.payload.get("text"),
        }
        for event in events
        if event.event_type == "SGE.PULL"
    ]
    packets = [
        str(event.payload.get("raw"))
        for event in events
        if event.event_type == "EAP.PACKET" and event.payload.get("raw") is not None
    ]

    return ReplayPlan(
        trace_id=trace_id,
        input_text=input_text,
        initial_state=initial_state,
        selected_contexts=selected_contexts,
        packets=packets,
        expected_output=expected_output,
        steps=_steps(input_text, initial_state, selected_contexts, packets, expected_output),
    )


def _first_payload_value(
    events: list[TraceEvent],
    event_type: str,
    key: str,
) -> Optional[str]:
    for event in events:
        if event.event_type == event_type and key in event.payload:
            return str(event.payload[key])
    return None


def _first_state(events: list[TraceEvent]) -> dict[str, Any]:
    for preferred in ("NST.BEFORE", "NST.SNAPSHOT"):
        for event in events:
            if event.event_type == preferred:
                state = event.payload.get("state")
                if isinstance(state, dict):
                    return state
    return {}


def _steps(
    input_text: Optional[str],
    initial_state: dict[str, Any],
    selected_contexts: list[dict[str, Any]],
    packets: list[str],
    expected_output: Optional[str],
) -> list[str]:
    steps = []
    if input_text is not None:
        steps.append("restore_input")
    if initial_state:
        steps.append("restore_initial_neurostate")
    if selected_contexts:
        steps.append("restore_selected_contexts")
    if packets:
        steps.append("replay_eap_packets")
    steps.append("run_agent")
    if expected_output is not None:
        steps.append("compare_output")
    return steps

