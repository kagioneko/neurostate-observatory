from __future__ import annotations

import json
from pathlib import Path
from typing import Iterable, Optional

from .event import TraceEvent


class JsonlTimelineStore:
    def __init__(self, path: str | Path) -> None:
        self.path = Path(path)

    def append(self, event: TraceEvent) -> TraceEvent:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.path.open("a", encoding="utf-8") as file:
            file.write(json.dumps(event.to_dict(), ensure_ascii=False) + "\n")
        return event

    def read_all(self) -> list[TraceEvent]:
        if not self.path.exists():
            return []
        events: list[TraceEvent] = []
        with self.path.open("r", encoding="utf-8") as file:
            for line in file:
                stripped = line.strip()
                if stripped:
                    events.append(TraceEvent.from_dict(json.loads(stripped)))
        return events

    def read_trace(self, trace_id: str) -> list[TraceEvent]:
        return [event for event in self.read_all() if event.trace_id == trace_id]

    def iter_trace(self, trace_id: Optional[str] = None) -> Iterable[TraceEvent]:
        for event in self.read_all():
            if trace_id is None or event.trace_id == trace_id:
                yield event

