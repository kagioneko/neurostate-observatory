from dataclasses import dataclass

from neuro_observatory import JsonlTimelineStore, Observer
from neuro_observatory.adapters import observe_eap_packet, observe_sge_results


@dataclass
class FakeGravityResult:
    text: str
    gravity: float
    distance: float
    current_mass: float


class FakePacket:
    def to_ascii(self) -> str:
        return ">SEC:XSS #ctx4 !9"


def test_observe_sge_results_accepts_dataclass(tmp_path) -> None:
    store = JsonlTimelineStore(tmp_path / "trace.jsonl")
    observer = Observer(store)

    observe_sge_results(
        observer,
        "t1",
        [FakeGravityResult("memory", 10.0, 0.1, 0.8)],
    )

    event = store.read_trace("t1")[0]
    assert event.event_type == "SGE.PULL"
    assert event.payload["gravity"] == 10.0
    assert event.payload["ctx"] == "#ctx1"


def test_observe_eap_packet_uses_ascii_when_available(tmp_path) -> None:
    store = JsonlTimelineStore(tmp_path / "trace.jsonl")
    observer = Observer(store)

    observe_eap_packet(observer, "t1", FakePacket())

    event = store.read_trace("t1")[0]
    assert event.payload["raw"] == ">SEC:XSS #ctx4 !9"

