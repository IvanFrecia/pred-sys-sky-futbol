"""Odds conversion, de-vig, edge, and Kelly sizing."""

from __future__ import annotations


def american_to_prob(odds: float) -> float:
    """Implied probability from American odds (before de-vig)."""
    if odds < 0:
        return (-odds) / ((-odds) + 100.0)
    return 100.0 / (odds + 100.0)


def decimal_to_prob(decimal_odds: float) -> float:
    return 1.0 / decimal_odds


def devig_multiplicative(probs: list[float]) -> list[float]:
    """Remove overround by normalizing raw implied probs."""
    s = sum(probs)
    if s <= 0:
        n = len(probs)
        return [1.0 / n] * n
    return [p / s for p in probs]


def edge(model_p: float, market_p: float) -> float:
    return model_p - market_p


def kelly_fraction(model_p: float, decimal_odds: float, fraction: float = 0.25) -> float:
    """Fractional Kelly. Returns 0 if no edge."""
    b = decimal_odds - 1.0
    if b <= 0:
        return 0.0
    q = 1.0 - model_p
    f = (b * model_p - q) / b
    return max(0.0, f * fraction)


def american_to_decimal(odds: float) -> float:
    if odds < 0:
        return 1.0 + (100.0 / (-odds))
    return 1.0 + (odds / 100.0)
