"""
Future model seats — LSTM form sequences & match-context transformers.

Not promoted to live ensemble until chronological holdout beats M2.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass
class SeatStatus:
    name: str
    status: str  # scaffolded | training | gated | promoted
    promotion_rule: str
    notes: str


SEATS = [
    SeatStatus(
        name="M3_LSTM_form",
        status="scaffolded",
        promotion_rule="ΔBrier vs M2 < 0 on chrono WC KO holdout AND ECE ≤ 0.05",
        notes="Input: last 10–20 matches per team (xG, rest days, Elo path).",
    ),
    SeatStatus(
        name="M4_Transformer_context",
        status="scaffolded",
        promotion_rule="beats M2/M3 on event-stream or lineup-text slice",
        notes="End-cases: event tokens, odds↔pitch cross-attention, path-to-final memory.",
    ),
]


def seat_registry() -> list[dict[str, Any]]:
    return [
        {
            "name": s.name,
            "status": s.status,
            "promotion_rule": s.promotion_rule,
            "notes": s.notes,
        }
        for s in SEATS
    ]


def lstm_form_stub(sequences: Any) -> dict[str, str]:
    """Placeholder — wire torch/keras when real sequences land."""
    return {
        "status": "scaffolded",
        "message": "Provide (batch, timesteps, features) sequences to train M3.",
    }


def transformer_context_stub(tokens: Any) -> dict[str, str]:
    return {
        "status": "scaffolded",
        "message": "Provide event/lineup/news token batches to train M4.",
    }
