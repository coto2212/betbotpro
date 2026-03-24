from __future__ import annotations

import pandas as pd


def cap_stake(
    bankroll: float,
    max_stake_pct: float = 0.01,
    min_stake: float = 0.01,
    round_to: int = 2,
) -> float:
    bankroll = float(bankroll or 0.0)
    max_stake_pct = float(max_stake_pct or 0.0)
    if bankroll <= 0 or max_stake_pct <= 0:
        return 0.0
    return round(max(bankroll * max_stake_pct, min_stake), round_to)


def apply_flat_risk(
    picks_df: pd.DataFrame,
    bankroll: float = 250.0,
    max_stake_pct: float = 0.01,
) -> pd.DataFrame:
    if picks_df is None or picks_df.empty:
        return pd.DataFrame()

    df = picks_df.copy()
    flat_stake = cap_stake(bankroll=bankroll, max_stake_pct=max_stake_pct)
    df["stake"] = flat_stake
    df["bankroll"] = float(bankroll)
    df["max_stake_pct"] = float(max_stake_pct)
    return df
