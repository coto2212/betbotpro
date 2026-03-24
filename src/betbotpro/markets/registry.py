from __future__ import annotations

from betbotpro.config import SETTINGS
from betbotpro.markets.definitions import (
    BTTS_FAMILY,
    CORNERS_FAMILY,
    DRAW_NO_BET_FAMILY,
    GOALS_FAMILY,
    MATCH_ODDS_FAMILY,
)


def build_market_registry() -> list[dict]:
    registry: list[dict] = []
    for line in SETTINGS.model.goals_lines:
        line_token = str(line).replace(".", "_")
        registry.append({
            "market_id": f"goals_ou_over_{line_token}",
            "family": GOALS_FAMILY,
            "selection_key": "over",
            "line": line,
            "target_builder": "target_goals_over",
            "model_name": "goals_poisson",
            "calibrator_name": SETTINGS.model.calibration,
            "metric_family": "binary_prob",
            "betfair_market_type": f"OVER_UNDER_{int(line*10):02d}",
            "supports_live": True,
        })
        registry.append({
            "market_id": f"goals_ou_under_{line_token}",
            "family": GOALS_FAMILY,
            "selection_key": "under",
            "line": line,
            "target_builder": "target_goals_under",
            "model_name": "goals_poisson",
            "calibrator_name": SETTINGS.model.calibration,
            "metric_family": "binary_prob",
            "betfair_market_type": f"OVER_UNDER_{int(line*10):02d}",
            "supports_live": True,
        })
    registry.extend([
        {
            "market_id": "btts_yes",
            "family": BTTS_FAMILY,
            "selection_key": "yes",
            "line": None,
            "target_builder": "target_btts_yes",
            "model_name": "goals_poisson",
            "calibrator_name": SETTINGS.model.calibration,
            "metric_family": "binary_prob",
            "betfair_market_type": "BOTH_TEAMS_TO_SCORE",
            "supports_live": True,
        },
        {
            "market_id": "match_odds_home",
            "family": MATCH_ODDS_FAMILY,
            "selection_key": "home",
            "line": None,
            "target_builder": "target_match_home",
            "model_name": "match_odds_model",
            "calibrator_name": SETTINGS.model.calibration,
            "metric_family": "multiclass_prob",
            "betfair_market_type": "MATCH_ODDS",
            "supports_live": True,
        },
        {
            "market_id": "match_odds_draw",
            "family": MATCH_ODDS_FAMILY,
            "selection_key": "draw",
            "line": None,
            "target_builder": "target_match_draw",
            "model_name": "match_odds_model",
            "calibrator_name": SETTINGS.model.calibration,
            "metric_family": "multiclass_prob",
            "betfair_market_type": "MATCH_ODDS",
            "supports_live": True,
        },
        {
            "market_id": "match_odds_away",
            "family": MATCH_ODDS_FAMILY,
            "selection_key": "away",
            "line": None,
            "target_builder": "target_match_away",
            "model_name": "match_odds_model",
            "calibrator_name": SETTINGS.model.calibration,
            "metric_family": "multiclass_prob",
            "betfair_market_type": "MATCH_ODDS",
            "supports_live": True,
        },
        {
            "market_id": "draw_no_bet_home",
            "family": DRAW_NO_BET_FAMILY,
            "selection_key": "home",
            "line": None,
            "target_builder": "target_dnb_home",
            "model_name": "match_odds_model",
            "calibrator_name": SETTINGS.model.calibration,
            "metric_family": "binary_prob",
            "betfair_market_type": "DRAW_NO_BET",
            "supports_live": True,
        },
        {
            "market_id": "draw_no_bet_away",
            "family": DRAW_NO_BET_FAMILY,
            "selection_key": "away",
            "line": None,
            "target_builder": "target_dnb_away",
            "model_name": "match_odds_model",
            "calibrator_name": SETTINGS.model.calibration,
            "metric_family": "binary_prob",
            "betfair_market_type": "DRAW_NO_BET",
            "supports_live": True,
        },
    ])
    for line in SETTINGS.model.corners_lines:
        line_token = str(line).replace(".", "_")
        registry.extend([
            {
                "market_id": f"corners_ou_over_{line_token}",
                "family": CORNERS_FAMILY,
                "selection_key": "over",
                "line": line,
                "target_builder": "target_corners_over",
                "model_name": "corners_ml",
                "calibrator_name": SETTINGS.model.calibration,
                "metric_family": "binary_prob",
                "betfair_market_type": "CORNERS_OVER_UNDER",
                "supports_live": False,
            },
            {
                "market_id": f"corners_ou_under_{line_token}",
                "family": CORNERS_FAMILY,
                "selection_key": "under",
                "line": line,
                "target_builder": "target_corners_under",
                "model_name": "corners_ml",
                "calibrator_name": SETTINGS.model.calibration,
                "metric_family": "binary_prob",
                "betfair_market_type": "CORNERS_OVER_UNDER",
                "supports_live": False,
            },
        ])
    return registry
