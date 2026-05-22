# Neurostate Observatory

> External observability for synthetic cognitive layers around LLM agents.

Neurostate Observatory does **not** inspect hidden model activations, attention
weights, or the private internals of an LLM. It observes the cognitive substrate
you build around the model: state snapshots, memory selection, packet traffic,
prompt assembly, response metadata, and before/after deltas.

It is designed to sit beside projects like:

- `neurostate-theory` / `neurostate-engine`: state and affect model
- `semantic-gravity-engine`: memory selection and gravity scores
- `esoteric-ai-protocol`: compact packet logs for agent communication

## Why

LLM applications often have useful external cognition:

- emotional or neurochemical state
- active cognitive biases
- memory recall and RAG selection
- agent-to-agent packets
- safety gates and policy decisions
- prompt-building choices

Those layers can be observed directly. This project turns them into a replayable
timeline.

## Event Model

Each event is a JSON object:

```json
{
  "trace_id": "t42",
  "event_type": "SGE.PULL",
  "timestamp": "2026-05-22T12:00:00Z",
  "agent_id": "agentA",
  "payload": {
    "ctx": "#ctx4",
    "gravity": 812.4,
    "distance": 0.08,
    "mass": 1.7
  }
}
```

Typical timeline:

```text
OBS.IN      user input observed
NST.BEFORE  neurostate snapshot before inference
SGE.PULL    memory selected by semantic gravity
EAP.PACKET  agent-to-agent packet
NST.AFTER   neurostate snapshot after inference
OBS.OUT     output metadata observed
```

## Install

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -e ".[dev]"
```

## CLI

Create a trace:

```bash
observatory trace --store traces.jsonl --trace-id t42 --agent agentA --input "XSS見て"
```

Append an EAP packet:

```bash
observatory packet --store traces.jsonl --trace-id t42 --agent agentA '>SEC:XSS #ctx4 !9'
```

Record a neurostate snapshot:

```bash
observatory state --store traces.jsonl --trace-id t42 --agent agentA --phase before dop=44 ser=51 stress=38
observatory state --store traces.jsonl --trace-id t42 --agent agentA --phase after dop=42 ser=49 stress=44
```

Record an SGE pull:

```bash
observatory sge --store traces.jsonl --trace-id t42 --agent agentA --ctx '#ctx4' --gravity 812.4 --distance 0.08 --mass 1.7
```

Record causal attribution:

```bash
observatory cause --store traces.jsonl --trace-id t42 --agent agentA \
  --target output \
  --source memory:#ctx4 \
  --source state:stress \
  --source packet:'>SEC:XSS #ctx4 !9' \
  --confidence 0.82
```

Summarize a trace:

```bash
observatory summary --store traces.jsonl --trace-id t42
```

Render a human-readable Markdown report:

```bash
observatory report --store traces.jsonl --trace-id t42 --output trace-t42.md
```

Build a replay plan:

```bash
observatory replay --store traces.jsonl --trace-id t42 --output replay-t42.json
```

Render a static HTML dashboard:

```bash
observatory dashboard --store traces.jsonl --trace-id t42 --output dashboard-t42.html
```

## Python API

```python
from neuro_observatory import JsonlTimelineStore, Observer

store = JsonlTimelineStore("traces.jsonl")
observer = Observer(store=store, agent_id="agentA")

trace_id = "t42"
observer.input(trace_id, text="XSS見て")
observer.neurostate(trace_id, phase="before", state={"dop": 44, "stress": 38})
observer.sge_pull(trace_id, ctx="#ctx4", gravity=812.4, distance=0.08, mass=1.7)
observer.eap_packet(trace_id, raw=">SEC:XSS #ctx4 !9")
observer.cause(trace_id, target="output", sources=["memory:#ctx4", "state:stress"])
observer.neurostate(trace_id, phase="after", state={"dop": 42, "stress": 44})
observer.output(trace_id, text="42行目にXSSリスクがあります")
```

Replay plans currently extract the deterministic inputs needed for a future
runner: user input, initial state, selected memories, EAP packets, and expected
output. They do not call an LLM by themselves.

## Design Principle

This project avoids the claim that an external tool can observe the true inner
life of a black-box LLM. The honest claim is stronger:

> If you build an external cognitive layer, you can make that layer observable,
> replayable, comparable, and debuggable.

## License

MIT
