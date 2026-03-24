from __future__ import annotations

import pandas as pd


def apply_live_market_filters(
    market_state_df: pd.DataFrame,
    availability_df: pd.DataFrame,
) -> pd.DataFrame:
    if market_state_df is None or market_state_df.empty:
        return pd.DataFrame()

    if availability_df is None or availability_df.empty:
        out = market_state_df.copy()
        out["available"] = False
        out["availability_reason"] = "no_availability_snapshot"
        out["live_allowed_now"] = False
        return out

    merged = market_state_df.merge(
        availability_df[["market_id", "available", "availability_reason"]],
        on="market_id",
        how="left",
    )

    merged["available"] = merged["available"].fillna(False)
    merged["availability_reason"] = merged["availability_reason"].fillna("market_not_mapped")
    merged["live_allowed_now"] = (
        merged["live_enabled"].fillna(False).astype(bool)
        & merged["available"].fillna(False).astype(bool)
    )

    return merged.sort_values(["live_allowed_now", "market_id"], ascending=[False, True]).reset_index(drop=True)
