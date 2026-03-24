from __future__ import annotations

import pandas as pd


BETFAIR_MARKET_TO_MARKET_ID = {
    "OVER_UNDER_15": ["goals_ou_over_1_5", "goals_ou_under_1_5"],
    "OVER_UNDER_25": ["goals_ou_over_2_5", "goals_ou_under_2_5"],
    "OVER_UNDER_35": ["goals_ou_over_3_5", "goals_ou_under_3_5"],
    "OVER_UNDER_45": ["goals_ou_over_4_5", "goals_ou_under_4_5"],
    "MATCH_ODDS": ["match_odds_home", "match_odds_draw", "match_odds_away"],
    "DRAW_NO_BET": ["draw_no_bet_home", "draw_no_bet_away"],
    "BOTH_TEAMS_TO_SCORE": ["btts_yes"],
    "OVER_UNDER_85_CORNERS": ["corners_ou_over_8_5", "corners_ou_under_8_5"],
    "OVER_UNDER_95_CORNERS": ["corners_ou_over_9_5", "corners_ou_under_9_5"],
}


def availability_from_betfair_catalogue(catalogue_df: pd.DataFrame) -> pd.DataFrame:
    if catalogue_df is None or catalogue_df.empty:
        return pd.DataFrame(
            columns=[
                "market_id",
                "betfair_market_type",
                "available",
                "availability_reason",
            ]
        )

    rows = []

    if "betfair_market_type" not in catalogue_df.columns:
        raise ValueError("catalogue_df debe contener la columna 'betfair_market_type'")

    seen_types = set(catalogue_df["betfair_market_type"].dropna().astype(str).unique())

    for bf_market_type, market_ids in BETFAIR_MARKET_TO_MARKET_ID.items():
        for market_id in market_ids:
            rows.append(
                {
                    "market_id": market_id,
                    "betfair_market_type": bf_market_type,
                    "available": bf_market_type in seen_types,
                    "availability_reason": (
                        "betfair_catalogue_present"
                        if bf_market_type in seen_types
                        else "betfair_catalogue_missing"
                    ),
                }
            )

    return pd.DataFrame(rows)
