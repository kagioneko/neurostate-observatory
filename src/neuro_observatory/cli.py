from __future__ import annotations

import argparse
import json
from pathlib import Path
from uuid import uuid4

from .observer import Observer
from .dashboard import render_html_dashboard
from .report import render_markdown_report
from .replay import build_replay_plan
from .store import JsonlTimelineStore
from .summary import summarize_trace


def main() -> None:
    parser = argparse.ArgumentParser(description="Observe synthetic cognitive traces.")
    parser.add_argument("--store", default="traces.jsonl", help="JSONL timeline path.")
    subparsers = parser.add_subparsers(dest="command", required=True)

    trace_cmd = subparsers.add_parser("trace", help="Create an input event.")
    _add_trace_args(trace_cmd)
    trace_cmd.add_argument("--input", required=True)

    packet_cmd = subparsers.add_parser("packet", help="Append an EAP packet event.")
    _add_trace_args(packet_cmd)
    packet_cmd.add_argument("packet")

    state_cmd = subparsers.add_parser("state", help="Append a neurostate event.")
    _add_trace_args(state_cmd)
    state_cmd.add_argument("--phase", choices=["before", "after", "snapshot"], required=True)
    state_cmd.add_argument("values", nargs="+", help="key=value state pairs")

    sge_cmd = subparsers.add_parser("sge", help="Append an SGE pull event.")
    _add_trace_args(sge_cmd)
    sge_cmd.add_argument("--ctx", required=True)
    sge_cmd.add_argument("--gravity", type=float, required=True)
    sge_cmd.add_argument("--distance", type=float, required=True)
    sge_cmd.add_argument("--mass", type=float, required=True)
    sge_cmd.add_argument("--rank", type=int)
    sge_cmd.add_argument("--text")

    out_cmd = subparsers.add_parser("output", help="Append an output event.")
    _add_trace_args(out_cmd)
    out_cmd.add_argument("--text", required=True)

    cause_cmd = subparsers.add_parser("cause", help="Append causal attribution tags.")
    _add_trace_args(cause_cmd)
    cause_cmd.add_argument("--target", required=True)
    cause_cmd.add_argument("--source", action="append", required=True)
    cause_cmd.add_argument("--confidence", type=float)
    cause_cmd.add_argument("--note")

    summary_cmd = subparsers.add_parser("summary", help="Summarize a trace.")
    summary_cmd.add_argument("--trace-id", required=True)

    report_cmd = subparsers.add_parser("report", help="Render a trace as Markdown.")
    report_cmd.add_argument("--trace-id", required=True)
    report_cmd.add_argument("--output", help="Optional output Markdown path.")

    replay_cmd = subparsers.add_parser("replay", help="Build a replay plan for a trace.")
    replay_cmd.add_argument("--trace-id", required=True)
    replay_cmd.add_argument("--output", help="Optional output JSON path.")

    dashboard_cmd = subparsers.add_parser("dashboard", help="Render a static HTML dashboard.")
    dashboard_cmd.add_argument("--trace-id", required=True)
    dashboard_cmd.add_argument("--output", required=True, help="Output HTML path.")

    args = parser.parse_args()
    store = JsonlTimelineStore(args.store)

    if args.command == "summary":
        print(json.dumps(summarize_trace(store.read_trace(args.trace_id)), ensure_ascii=False, indent=2))
        return
    if args.command == "report":
        markdown = render_markdown_report(store.read_trace(args.trace_id))
        if args.output:
            Path(args.output).write_text(markdown, encoding="utf-8")
        else:
            print(markdown, end="")
        return
    if args.command == "replay":
        plan = build_replay_plan(store.read_trace(args.trace_id)).to_dict()
        encoded = json.dumps(plan, ensure_ascii=False, indent=2)
        if args.output:
            Path(args.output).write_text(encoded + "\n", encoding="utf-8")
        else:
            print(encoded)
        return
    if args.command == "dashboard":
        html = render_html_dashboard(store.read_trace(args.trace_id))
        Path(args.output).write_text(html, encoding="utf-8")
        print(args.output)
        return

    trace_id = args.trace_id or uuid4().hex[:8]
    observer = Observer(store=store, agent_id=args.agent)

    if args.command == "trace":
        event = observer.input(trace_id, args.input)
    elif args.command == "packet":
        event = observer.eap_packet(trace_id, args.packet)
    elif args.command == "state":
        event = observer.neurostate(trace_id, phase=args.phase, state=_parse_pairs(args.values))
    elif args.command == "sge":
        event = observer.sge_pull(
            trace_id,
            ctx=args.ctx,
            gravity=args.gravity,
            distance=args.distance,
            mass=args.mass,
            text=args.text,
            rank=args.rank,
        )
    elif args.command == "output":
        event = observer.output(trace_id, args.text)
    elif args.command == "cause":
        event = observer.cause(
            trace_id,
            target=args.target,
            sources=args.source,
            confidence=args.confidence,
            note=args.note,
        )
    else:
        raise SystemExit(f"unknown command: {args.command}")

    print(json.dumps(event.to_dict(), ensure_ascii=False))


def _add_trace_args(command: argparse.ArgumentParser) -> None:
    command.add_argument("--trace-id", required=False)
    command.add_argument("--agent", required=False)


def _parse_pairs(values: list[str]) -> dict[str, object]:
    parsed: dict[str, object] = {}
    for item in values:
        if "=" not in item:
            raise SystemExit(f"invalid state pair: {item}")
        key, value = item.split("=", 1)
        parsed[key] = _coerce(value)
    return parsed


def _coerce(value: str) -> object:
    lowered = value.lower()
    if lowered == "true":
        return True
    if lowered == "false":
        return False
    try:
        if "." in value:
            return float(value)
        return int(value)
    except ValueError:
        return value


if __name__ == "__main__":
    main()
