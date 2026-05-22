from neuro_observatory import JsonlTimelineStore, Observer, diff_snapshots
from neuro_observatory.summary import summarize_trace


def test_observer_writes_and_reads_trace(tmp_path) -> None:
    store = JsonlTimelineStore(tmp_path / "trace.jsonl")
    observer = Observer(store, agent_id="agentA")

    observer.input("t42", "XSS見て")
    observer.neurostate("t42", phase="before", state={"stress": 38})
    observer.sge_pull("t42", ctx="#ctx4", gravity=812.4, distance=0.08, mass=1.7)
    observer.eap_packet("t42", ">SEC:XSS #ctx4 !9")
    observer.cause("t42", target="output", sources=["memory:#ctx4"], confidence=0.8)
    observer.output("t42", "42行目にリスク")

    events = store.read_trace("t42")

    assert len(events) == 6
    assert events[0].event_type == "OBS.IN"
    assert events[0].agent_id == "agentA"
    assert events[2].payload["ctx"] == "#ctx4"
    assert events[4].event_type == "OBS.CAUSE"


def test_snapshot_delta_numeric_and_text() -> None:
    delta = diff_snapshots(
        {"stress": 38, "mood": "calm"},
        {"stress": 44, "mood": "alert"},
    )

    assert delta["stress"] == {"before": 38, "after": 44, "delta": 6}
    assert delta["mood"] == {"before": "calm", "after": "alert"}


def test_summary_counts_events(tmp_path) -> None:
    store = JsonlTimelineStore(tmp_path / "trace.jsonl")
    observer = Observer(store)
    observer.input("t1", "hello")
    observer.sge_pull("t1", ctx="#ctx1", gravity=1.0, distance=0.3, mass=1.0)
    observer.sge_pull("t1", ctx="#ctx2", gravity=2.0, distance=0.2, mass=1.0)
    observer.eap_packet("t1", ">DAT:SUM #ctx1 !3")
    observer.cause("t1", target="output", sources=["memory:#ctx2"])

    summary = summarize_trace(store.read_trace("t1"))

    assert summary["events"] == 5
    assert summary["sge_pulls"] == 2
    assert summary["eap_packets"] == 1
    assert summary["causal_tags"] == 1
    assert summary["top_gravity"]["ctx"] == "#ctx2"
