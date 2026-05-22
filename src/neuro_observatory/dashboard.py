from __future__ import annotations

from html import escape
from typing import Any

from .event import TraceEvent
from .summary import summarize_trace


def render_html_dashboard(events: list[TraceEvent]) -> str:
    summary = summarize_trace(events)
    title = f"Trace {summary['trace_id'] or 'unknown'}"
    return "\n".join(
        [
            "<!doctype html>",
            '<html lang="en">',
            "<head>",
            '<meta charset="utf-8">',
            '<meta name="viewport" content="width=device-width, initial-scale=1">',
            f"<title>{escape(title)} Observatory</title>",
            "<style>",
            _css(),
            "</style>",
            "</head>",
            "<body>",
            f"<header><h1>{escape(title)}</h1><p>Cognitive substrate observability snapshot</p></header>",
            '<main class="layout">',
            _summary_card(summary),
            _state_card(events),
            _sge_card(events),
            _packet_card(events),
            _cause_card(events),
            _timeline_card(events),
            "</main>",
            "</body>",
            "</html>",
        ]
    )


def _summary_card(summary: dict[str, Any]) -> str:
    items = [
        ("Events", summary["events"]),
        ("SGE pulls", summary["sge_pulls"]),
        ("EAP packets", summary["eap_packets"]),
        ("State events", summary["state_events"]),
        ("Causal tags", summary["causal_tags"]),
    ]
    body = "".join(
        f'<div class="metric"><span>{escape(label)}</span><strong>{escape(str(value))}</strong></div>'
        for label, value in items
    )
    return f'<section class="panel"><h2>Summary</h2><div class="metrics">{body}</div></section>'


def _state_card(events: list[TraceEvent]) -> str:
    state_events = [event for event in events if event.event_type.startswith("NST.")]
    if not state_events:
        return '<section class="panel"><h2>Neurostate</h2><p class="empty">No state events.</p></section>'
    rows = []
    for event in state_events:
        state = event.payload.get("state") or event.payload.get("delta") or event.payload
        rows.append(
            f"<tr><td>{escape(event.event_type)}</td><td><code>{escape(str(state))}</code></td></tr>"
        )
    return _table_panel("Neurostate", ["Event", "State"], rows)


def _sge_card(events: list[TraceEvent]) -> str:
    sge_events = [event for event in events if event.event_type == "SGE.PULL"]
    if not sge_events:
        return '<section class="panel"><h2>Memory Gravity</h2><p class="empty">No memory pulls.</p></section>'
    rows = []
    for event in sge_events:
        payload = event.payload
        rows.append(
            "<tr>"
            f"<td>{escape(str(payload.get('ctx', '')))}</td>"
            f"<td>{escape(str(payload.get('gravity', '')))}</td>"
            f"<td>{escape(str(payload.get('distance', '')))}</td>"
            f"<td>{escape(str(payload.get('mass', '')))}</td>"
            "</tr>"
        )
    return _table_panel("Memory Gravity", ["Context", "Gravity", "Distance", "Mass"], rows)


def _packet_card(events: list[TraceEvent]) -> str:
    packet_events = [event for event in events if event.event_type == "EAP.PACKET"]
    if not packet_events:
        return '<section class="panel"><h2>EAP Packets</h2><p class="empty">No packets.</p></section>'
    packets = "".join(
        f"<pre>{escape(str(event.payload.get('raw', '')))}</pre>" for event in packet_events
    )
    return f'<section class="panel"><h2>EAP Packets</h2>{packets}</section>'


def _cause_card(events: list[TraceEvent]) -> str:
    cause_events = [event for event in events if event.event_type == "OBS.CAUSE"]
    if not cause_events:
        return '<section class="panel"><h2>Causal Tags</h2><p class="empty">No causal tags.</p></section>'
    rows = []
    for event in cause_events:
        payload = event.payload
        rows.append(
            "<tr>"
            f"<td>{escape(str(payload.get('target', '')))}</td>"
            f"<td>{escape(', '.join(str(source) for source in payload.get('sources', [])))}</td>"
            f"<td>{escape(str(payload.get('confidence', '')))}</td>"
            "</tr>"
        )
    return _table_panel("Causal Tags", ["Target", "Sources", "Confidence"], rows)


def _timeline_card(events: list[TraceEvent]) -> str:
    rows = []
    for event in events:
        rows.append(
            "<tr>"
            f"<td>{escape(event.timestamp)}</td>"
            f"<td>{escape(event.agent_id or '')}</td>"
            f"<td>{escape(event.event_type)}</td>"
            f"<td><code>{escape(str(event.payload))}</code></td>"
            "</tr>"
        )
    return _table_panel("Timeline", ["Time", "Agent", "Event", "Payload"], rows, wide=True)


def _table_panel(title: str, headers: list[str], rows: list[str], *, wide: bool = False) -> str:
    class_name = "panel wide" if wide else "panel"
    head = "".join(f"<th>{escape(header)}</th>" for header in headers)
    body = "".join(rows)
    return (
        f'<section class="{class_name}"><h2>{escape(title)}</h2>'
        f"<table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></section>"
    )


def _css() -> str:
    return """
:root {
  color-scheme: light;
  --bg: #f6f7f9;
  --panel: #ffffff;
  --text: #17202a;
  --muted: #657080;
  --line: #d8dee8;
  --accent: #006d77;
}
* { box-sizing: border-box; }
body {
  margin: 0;
  background: var(--bg);
  color: var(--text);
  font-family: Inter, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
}
header {
  padding: 28px 32px 18px;
  border-bottom: 1px solid var(--line);
  background: var(--panel);
}
h1 { margin: 0; font-size: 28px; letter-spacing: 0; }
h2 { margin: 0 0 14px; font-size: 16px; letter-spacing: 0; }
p { margin: 8px 0 0; color: var(--muted); }
.layout {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 16px;
  padding: 18px;
}
.panel {
  background: var(--panel);
  border: 1px solid var(--line);
  border-radius: 8px;
  padding: 16px;
  overflow: auto;
}
.wide { grid-column: 1 / -1; }
.metrics {
  display: grid;
  grid-template-columns: repeat(5, minmax(90px, 1fr));
  gap: 10px;
}
.metric {
  border: 1px solid var(--line);
  border-radius: 6px;
  padding: 10px;
}
.metric span { display: block; color: var(--muted); font-size: 12px; }
.metric strong { display: block; margin-top: 6px; font-size: 20px; color: var(--accent); }
table { width: 100%; border-collapse: collapse; font-size: 13px; }
th, td { border-bottom: 1px solid var(--line); padding: 8px; text-align: left; vertical-align: top; }
th { color: var(--muted); font-weight: 600; }
code, pre {
  font-family: "SFMono-Regular", Consolas, "Liberation Mono", monospace;
  font-size: 12px;
}
pre {
  margin: 0 0 10px;
  padding: 10px;
  border-radius: 6px;
  background: #111827;
  color: #e5e7eb;
  white-space: pre-wrap;
}
.empty { color: var(--muted); }
@media (max-width: 760px) {
  .layout { grid-template-columns: 1fr; padding: 12px; }
  .metrics { grid-template-columns: repeat(2, minmax(0, 1fr)); }
  header { padding: 22px 18px 14px; }
}
"""

