from __future__ import annotations

import pandas as pd


def _implied_prob(odds: pd.Series) -> pd.Series:
    odds = pd.to_numeric(odds, errors="coerce")
    return 1.0 / odds


def score_live_candidates(
    live_market_view_df: pd.DataFrame,
    fixture_odds_df: pd.DataFrame,
) -> pd.DataFrame:
    if live_market_view_df is None or live_market_view_df.empty:
        return pd.DataFrame()

    if fixture_odds_df is None or fixture_odds_df.empty:
        return pd.DataFrame()

    allowed = live_market_view_df[live_market_view_df["live_allowed_now"] == True].copy()
    if allowed.empty:
        return pd.DataFrame()

    required_cols = [
        "fixture_id",
        "league",
        "home_team",
        "away_team",
        "kickoff_utc",
        "market_id",
        "family",
        "selection_key",
        "line",
        "odds",
        "model_prob",
    ]
    missing = [c for c in required_cols if c not in fixture_odds_df.columns]
    if missing:
        raise ValueError(f"fixture_odds_df no tiene columnas requeridas: {missing}")

    allowed_cols = [c for c in allowed.columns if c not in {"fixture_id", "league", "home_team", "away_team", "kickoff_utc", "odds", "model_prob"}]
    merged = fixture_odds_df.merge(
        allowed[allowed_cols],
        on="market_id",
        how="inner",
    )

    if merged.empty:
        return pd.DataFrame()

    merged["odds"] = pd.to_numeric(merged["odds"], errors="coerce")
    merged["model_prob"] = pd.to_numeric(merged["model_prob"], errors="coerce")
    merged["line"] = pd.to_numeric(merged["line"], errors="coerce")
    merged = merged.dropna(subset=["odds", "model_prob"])

    merged = merged[merged["odds"] > 1.01].copy()
    if merged.empty:
        return pd.DataFrame()

    merged["implied_prob"] = _implied_prob(merged["odds"])
    merged["edge"] = merged["model_prob"] - merged["implied_prob"]
    merged["ev"] = (merged["model_prob"] * merged["odds"]) - 1.0

    merged["fixture_label"] = (
        merged["home_team"].astype(str) + " vs " + merged["away_team"].astype(str)
    )

    return merged.sort_values(
        ["ev", "edge", "fixture_id", "market_id"],
        ascending=[False, False, True, True],
    ).reset_index(drop=True)