from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone


@dataclass
class TraceEvent:
    name: str
    detail: str
    timestamp: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


@dataclass
class AgentTrace:
    query: str
    events: list[TraceEvent] = field(default_factory=list)

    def add(self, name: str, detail: str) -> None:
        self.events.append(TraceEvent(name=name, detail=detail))

    def to_lines(self) -> list[str]:
        return [f"[{event.timestamp}] {event.name}: {event.detail}" for event in self.events]

