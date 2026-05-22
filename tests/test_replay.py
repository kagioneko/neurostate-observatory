from neuro_observatory import JsonlTimelineStore, Observer, build_replay_plan


def test_build_replay_plan_extracts_replay_inputs(tmp_path) -> None:
    store = JsonlTimelineStore(tmp_path / "trace.jsonl")
    observer = Observer(store)
    observer.input("t42", "XSS見て")
    observer.neurostate("t42", phase="before", state={"stress": 38})
    observer.sge_pull(
        "t42",
        ctx="#ctx4",
        gravity=812.4,
        distance=0.08,
        mass=1.7,
        text="dangerous HTML rendering",
    )
    observer.eap_packet("t42", ">SEC:XSS #ctx4 !9")
    observer.output("t42", "42行目にXSSリスク")

    plan = build_replay_plan(store.read_trace("t42"))

    assert plan.trace_id == "t42"
    assert plan.input_text == "XSS見て"
    assert plan.initial_state == {"stress": 38}
    assert plan.selected_contexts[0]["ctx"] == "#ctx4"
    assert plan.packets == [">SEC:XSS #ctx4 !9"]
    assert plan.expected_output == "42行目にXSSリスク"
    assert plan.steps == [
        "restore_input",
        "restore_initial_neurostate",
        "restore_selected_contexts",
        "replay_eap_packets",
        "run_agent",
        "compare_output",
    ]

