from neuro_observatory import JsonlTimelineStore, Observer, render_markdown_report


def test_render_markdown_report_includes_core_sections(tmp_path) -> None:
    store = JsonlTimelineStore(tmp_path / "trace.jsonl")
    observer = Observer(store, agent_id="agentA")
    observer.input("t42", "XSS見て")
    observer.neurostate("t42", phase="before", state={"stress": 38, "trust": 62})
    observer.sge_pull(
        "t42",
        ctx="#ctx4",
        gravity=812.4,
        distance=0.08,
        mass=1.7,
        text="dangerous HTML rendering",
        rank=1,
    )
    observer.eap_packet("t42", ">SEC:XSS #ctx4 !9")
    observer.neurostate("t42", phase="after", state={"stress": 44, "trust": 62})
    observer.cause(
        "t42",
        target="output",
        sources=["memory:#ctx4", "state:stress"],
        confidence=0.82,
        note="answer cites selected memory",
    )
    observer.output("t42", "42行目にXSSリスク")

    report = render_markdown_report(store.read_trace("t42"))

    assert "# Trace Report: t42" in report
    assert "## Neurostate" in report
    assert "`stress`: `38` -> `44` (`+6`)" in report
    assert "## Memory Gravity" in report
    assert "#ctx4" in report
    assert "## EAP Packets" in report
    assert ">SEC:XSS #ctx4 !9" in report
    assert "## Causal Tags" in report
    assert "memory:#ctx4, state:stress" in report
