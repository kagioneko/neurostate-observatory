from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Optional
from uuid import uuid4


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


@dataclass(frozen=True)
class TraceEvent:
    trace_id: str
    event_type: str
    payload: dict[str, Any] = field(default_factory=dict)
    agent_id: Optional[str] = None
    timestamp: str = field(default_factory=utc_now_iso)
    event_id: str = field(default_factory=lambda: uuid4().hex)

    def to_dict(self) -> dict[str, Any]:
        return {
            "event_id": self.event_id,
            "trace_id": self.trace_id,
            "event_type": self.event_type,
            "timestamp": self.timestamp,
            "agent_id": self.agent_id,
            "payload": self.payload,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "TraceEvent":
        return cls(
            event_id=data["event_id"],
            trace_id=data["trace_id"],
            event_type=data["event_type"],
            timestamp=data["timestamp"],
            agent_id=data.get("agent_id"),
            payload=data.get("payload", {}),
        )

