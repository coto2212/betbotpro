from __future__ import annotations


def implied_probability(odds: float) -> float:
    return 0.0 if odds <= 0 else 1.0 / odds


def edge(probability: float, odds: float) -> float:
    return probability - implied_probability(odds)


def expected_value(probability: float, odds: float) -> float:
    return (probability * odds) - 1.0
