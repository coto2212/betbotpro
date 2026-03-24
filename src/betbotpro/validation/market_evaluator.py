from __future__ import annotations

from typing import List

import numpy as np
import pandas as pd

from betbotpro.markets.registry import build_market_registry
from betbotpro.markets.targets import build_target_for_market_row
from betbotpro.validation.metrics import summarize_binary_metrics
from betbotpro.validation.thresholds import decide_operational_status, decide_quality_status
from betbotpro.validation.walkforward import build_walkforward_windows, split_window


def _safe_series(df: pd.DataFrame, col: str, default: float = 0.0) -> pd.Series:
    alt_cols = {
        "FTHG": ["FTHG", "goals_home"],
        "FTAG": ["FTAG", "goals_away"],
        "HC": ["HC", "corners_home"],
        "AC": ["AC", "corners_away"],
    }
    for candidate in alt_cols.get(col, [col]):
        if candidate in df.columns:
            return pd.to_numeric(df[candidate], errors="coerce").fillna(default)
    return pd.Series(default, index=df.index, dtype=float)


def _heuristic_probability(df: pd.DataFrame, market_row: pd.Series) -> np.ndarray:
    family = str(market_row["family"])
    selection_key = str(market_row["selection_key"])
    line = market_row.get("line", np.nan)

    home_goals = _safe_series(df, "FTHG")
    away_goals = _safe_series(df, "FTAG")
    total_goals = home_goals + away_goals

    if family == "goals_ou":
        threshold = float(line)
        base = 1 / (1 + np.exp(-(total_goals - threshold)))
        if selection_key == "under":
            base = 1 - base
        return np.clip(base, 0.02, 0.98)

    if family == "btts":
        both = ((home_goals > 0) & (away_goals > 0)).astype(float)
        base = 0.35 + 0.45 * both
        return np.clip(base, 0.02, 0.98)

    if family == "match_odds":
        gd = (home_goals - away_goals).fillna(0)
        if selection_key == "home":
            base = 1 / (1 + np.exp(-gd))
        elif selection_key == "away":
            base = 1 / (1 + np.exp(gd))
        else:
            base = np.exp(-np.abs(gd))
        return np.clip(base, 0.02, 0.98)

    if family == "draw_no_bet":
        gd = (home_goals - away_goals).fillna(0)
        if selection_key == "home":
            base = 1 / (1 + np.exp(-gd))
        else:
            base = 1 / (1 + np.exp(gd))
        return np.clip(base, 0.02, 0.98)

    if family == "corners_ou":
        home_corners = _safe_series(df, "HC")
        away_corners = _safe_series(df, "AC")
        total_corners = home_corners + away_corners
        threshold = float(line)
        base = 1 / (1 + np.exp(-(total_corners - threshold)))
        if selection_key == "under":
            base = 1 - base
        return np.clip(base, 0.02, 0.98)

    return np.full(len(df), 0.5)


def evaluate_markets(historical_df: pd.DataFrame) -> pd.DataFrame:
    registry = pd.DataFrame(build_market_registry())
    windows = build_walkforward_windows(historical_df)
    rows: List[dict] = []

    for _, market_row in registry.iterrows():
        all_true = []
        all_prob = []

        for window in windows:
            _train_df, valid_df = split_window(historical_df, window)
            if valid_df.empty:
                continue

            y_true = build_target_for_market_row(valid_df, market_row)
            y_prob = _heuristic_probability(valid_df, market_row)

            all_true.extend(list(y_true.astype(float)))
            all_prob.extend(list(np.asarray(y_prob, dtype=float)))

        metrics = summarize_binary_metrics(all_true, all_prob)
        metrics["n_windows"] = len(windows)

        quality_status = decide_quality_status(metrics)
        operational_status = decide_operational_status(quality_status, str(market_row["family"]))

        rows.append({
            "market_id": market_row["market_id"],
            "family": market_row["family"],
            "selection_key": market_row["selection_key"],
            "line": market_row["line"],
            "quality_status": quality_status,
            "operational_status": operational_status,
            "live_enabled": operational_status == "live_enabled",
            "sample_size_validation": metrics["sample_size_validation"],
            "brier": metrics["brier"],
            "log_loss": metrics["log_loss"],
            "hit_rate": metrics["hit_rate"],
            "calibration_error": metrics["calibration_error"],
            "n_windows": metrics["n_windows"],
            "notes": "walk-forward heurístico inicial v4.1",
        })

    return pd.DataFrame(rows)
