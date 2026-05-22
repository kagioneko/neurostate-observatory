from __future__ import annotations

from typing import Any, Optional

from .event import TraceEvent
from .snapshot import diff_snapshots
from .store import JsonlTimelineStore


class Observer:
    def __init__(self, store: JsonlTimelineStore, agent_id: Optional[str] = None) -> None:
        self.store = store
        self.agent_id = agent_id

    def emit(
        self,
        trace_id: str,
        event_type: str,
        payload: Optional[dict[str, Any]] = None,
        *,
        agent_id: Optional[str] = None,
    ) -> TraceEvent:
        event = TraceEvent(
            trace_id=trace_id,
            event_type=event_type,
            agent_id=agent_id or self.agent_id,
            payload=payload or {},
        )
        return self.store.append(event)

    def input(self, trace_id: str, text: str, **metadata: Any) -> TraceEvent:
        return self.emit(
            trace_id,
            "OBS.IN",
            {"text": text, "chars": len(text), **metadata},
        )

    def output(self, trace_id: str, text: str, **metadata: Any) -> TraceEvent:
        return self.emit(
            trace_id,
            "OBS.OUT",
            {"text": text, "chars": len(text), **metadata},
        )

    def neurostate(
        self,
        trace_id: str,
        *,
        phase: str,
        state: dict[str, Any],
    ) -> TraceEvent:
        normalized_phase = phase.upper()
        if normalized_phase not in {"BEFORE", "AFTER", "SNAPSHOT"}:
            raise ValueError("phase must be before, after, or snapshot")
        return self.emit(trace_id, f"NST.{normalized_phase}", {"state": state})

    def neurostate_delta(
        self,
        trace_id: str,
        before: dict[str, Any],
        after: dict[str, Any],
    ) -> TraceEvent:
        return self.emit(
            trace_id,
            "NST.DELTA",
            {"delta": diff_snapshots(before, after), "before": before, "after": after},
        )

    def sge_pull(
        self,
        trace_id: str,
        *,
        ctx: str,
        gravity: float,
        distance: float,
        mass: float,
        text: Optional[str] = None,
        rank: Optional[int] = None,
    ) -> TraceEvent:
        payload: dict[str, Any] = {
            "ctx": ctx,
            "gravity": gravity,
            "distance": distance,
            "mass": mass,
        }
        if text is not None:
            payload["text"] = text
        if rank is not None:
            payload["rank"] = rank
        return self.emit(trace_id, "SGE.PULL", payload)

    def eap_packet(self, trace_id: str, raw: str, **metadata: Any) -> TraceEvent:
        return self.emit(trace_id, "EAP.PACKET", {"raw": raw, **metadata})

    def decision(self, trace_id: str, label: str, **metadata: Any) -> TraceEvent:
        return self.emit(trace_id, "OBS.DECISION", {"label": label, **metadata})

    def cause(
        self,
        trace_id: str,
        *,
        target: str,
        sources: list[str],
        confidence: Optional[float] = None,
        note: Optional[str] = None,
    ) -> TraceEvent:
        payload: dict[str, Any] = {"target": target, "sources": sources}
        if confidence is not None:
            if not 0 <= confidence <= 1:
                raise ValueError("confidence must be between 0 and 1")
            payload["confidence"] = confidence
        if note is not None:
            payload["note"] = note
        return self.emit(trace_id, "OBS.CAUSE", payload)
