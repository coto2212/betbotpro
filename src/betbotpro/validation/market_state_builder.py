from __future__ import annotations

import pandas as pd


BASE_COLUMNS = [
    "market_id",
    "family",
    "selection_key",
    "line",
    "quality_status",
    "operational_status",
    "live_enabled",
    "sample_size_validation",
    "brier",
    "log_loss",
    "hit_rate",
    "calibration_error",
    "n_windows",
    "roi",
    "profit",
    "positive_window_rate",
    "max_drawdown",
    "window_brier_std",
    "objective_score",
    "best_variant",
    "best_calibration_method",
    "policy_name",
    "policy_min_edge",
    "policy_min_ev",
    "policy_min_model_prob",
    "policy_min_odds",
    "policy_max_odds",
    "policy_market_scope",
    "policy_league_filter_mode",
    "policy_allowed_leagues",
    "notes",
]


def build_empty_market_state() -> pd.DataFrame:
    return pd.DataFrame(columns=BASE_COLUMNS)


def build_market_state(validation_df: pd.DataFrame) -> pd.DataFrame:
    if validation_df is None or validation_df.empty:
        return build_empty_market_state()

    existing = [c for c in BASE_COLUMNS if c in validation_df.columns]
    out = validation_df[existing].copy()
    return out.sort_values(["family", "market_id"]).reset_index(drop=True)
