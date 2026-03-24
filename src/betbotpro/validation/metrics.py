from __future__ import annotations

from typing import Dict

import numpy as np


def binary_brier(y_true, y_prob) -> float:
    y_true = np.asarray(y_true, dtype=float)
    y_prob = np.asarray(y_prob, dtype=float)
    if len(y_true) == 0:
        return float("nan")
    return float(np.mean((y_prob - y_true) ** 2))


def binary_log_loss(y_true, y_prob, eps: float = 1e-12) -> float:
    y_true = np.asarray(y_true, dtype=float)
    y_prob = np.asarray(y_prob, dtype=float)
    if len(y_true) == 0:
        return float("nan")
    y_prob = np.clip(y_prob, eps, 1 - eps)
    return float(-np.mean(y_true * np.log(y_prob) + (1 - y_true) * np.log(1 - y_prob)))


def hit_rate(y_true, y_prob, threshold: float = 0.5) -> float:
    y_true = np.asarray(y_true, dtype=float)
    y_prob = np.asarray(y_prob, dtype=float)
    if len(y_true) == 0:
        return float("nan")
    y_pred = (y_prob >= threshold).astype(int)
    return float(np.mean(y_pred == y_true))


def calibration_error(y_true, y_prob, bins: int = 10) -> float:
    y_true = np.asarray(y_true, dtype=float)
    y_prob = np.asarray(y_prob, dtype=float)
    if len(y_true) == 0:
        return float("nan")

    edges = np.linspace(0.0, 1.0, bins + 1)
    total = 0.0

    for i in range(bins):
        lo, hi = edges[i], edges[i + 1]
        if i == bins - 1:
            mask = (y_prob >= lo) & (y_prob <= hi)
        else:
            mask = (y_prob >= lo) & (y_prob < hi)

        if not np.any(mask):
            continue

        avg_prob = float(np.mean(y_prob[mask]))
        avg_true = float(np.mean(y_true[mask]))
        weight = float(np.mean(mask))
        total += abs(avg_prob - avg_true) * weight

    return float(total)


def summarize_binary_metrics(y_true, y_prob) -> Dict[str, float]:
    return {
        "sample_size_validation": int(len(y_true)),
        "brier": binary_brier(y_true, y_prob),
        "log_loss": binary_log_loss(y_true, y_prob),
        "hit_rate": hit_rate(y_true, y_prob),
        "calibration_error": calibration_error(y_true, y_prob),
    }
