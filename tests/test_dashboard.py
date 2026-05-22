from neuro_observatory import JsonlTimelineStore, Observer, render_html_dashboard


def test_render_html_dashboard_includes_observability_panels(tmp_path) -> None:
    store = JsonlTimelineStore(tmp_path / "trace.jsonl")
    observer = Observer(store, agent_id="agentA")
    observer.input("t42", "XSS見て")
    observer.neurostate("t42", phase="before", state={"stress": 38})
    observer.sge_pull("t42", ctx="#ctx4", gravity=812.4, distance=0.08, mass=1.7)
    observer.eap_packet("t42", ">SEC:XSS #ctx4 !9")
    observer.cause("t42", target="output", sources=["memory:#ctx4"], confidence=0.8)

    html = render_html_dashboard(store.read_trace("t42"))

    assert "<!doctype html>" in html
    assert "Trace t42" in html
    assert "Memory Gravity" in html
    assert "&gt;SEC:XSS #ctx4 !9" in html
    assert "memory:#ctx4" in html

