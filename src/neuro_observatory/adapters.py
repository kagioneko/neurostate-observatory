from __future__ import annotations

from dataclasses import asdict, is_dataclass
from typing import Any

from .observer import Observer


def observe_sge_results(
    observer: Observer,
    trace_id: str,
    results: list[Any],
    *,
    ctx_prefix: str = "#ctx",
) -> None:
    for rank, result in enumerate(results, start=1):
        payload = _object_to_dict(result)
        text = payload.get("text")
        gravity = float(payload.get("gravity", 0.0))
        distance = float(payload.get("distance", 0.0))
        mass = float(payload.get("current_mass", payload.get("mass", 0.0)))
        ctx = str(payload.get("ctx", f"{ctx_prefix}{rank}"))
        observer.sge_pull(
            trace_id,
            ctx=ctx,
            gravity=gravity,
            distance=distance,
            mass=mass,
            text=text,
            rank=rank,
        )


def observe_neurostate_object(
    observer: Observer,
    trace_id: str,
    neurostate: Any,
    *,
    phase: str,
) -> None:
    observer.neurostate(trace_id, phase=phase, state=_object_to_dict(neurostate))


def observe_eap_packet(observer: Observer, trace_id: str, packet: Any) -> None:
    raw = packet if isinstance(packet, str) else _packet_to_string(packet)
    observer.eap_packet(trace_id, raw=raw)


def _object_to_dict(value: Any) -> dict[str, Any]:
    if isinstance(value, dict):
        return dict(value)
    if is_dataclass(value):
        return asdict(value)
    if hasattr(value, "to_dict"):
        result = value.to_dict()
        if isinstance(result, dict):
            return result
    if hasattr(value, "__dict__"):
        return dict(value.__dict__)
    raise TypeError(f"cannot convert {type(value).__name__} to dict")


def _packet_to_string(packet: Any) -> str:
    if hasattr(packet, "to_ascii"):
        return str(packet.to_ascii())
    if hasattr(packet, "to_unicode"):
        return str(packet.to_unicode())
    return str(packet)

