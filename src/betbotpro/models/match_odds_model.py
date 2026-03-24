from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

from betbotpro.models.goals_poisson import predict_fixture_distribution


def fit_match_odds_model(historical_df: pd.DataFrame, goals_model: dict) -> dict:
    required = ["league", "home", "away", "goals_home", "goals_away"]
    missing = [c for c in required if c not in historical_df.columns]
    if missing:
        raise ValueError(f"historical_df no tiene columnas requeridas: {missing}")

    records = []
    for _, row in historical_df.iterrows():
        dist = predict_fixture_distribution(
            goals_model,
            league=str(row["league"]),
            home_team=str(row["home"]),
            away_team=str(row["away"]),
        )
        records.append({
            "p_home": float(dist["match_odds_home"]),
            "p_draw": float(dist["match_odds_draw"]),
            "p_away": float(dist["match_odds_away"]),
            "y_home": 1 if float(row["goals_home"]) > float(row["goals_away"]) else 0,
            "y_draw": 1 if float(row["goals_home"]) == float(row["goals_away"]) else 0,
            "y_away": 1 if float(row["goals_home"]) < float(row["goals_away"]) else 0,
        })
    df = pd.DataFrame(records)
    avg_pred = df[["p_home", "p_draw", "p_away"]].mean()
    avg_true = df[["y_home", "y_draw", "y_away"]].mean()

    def scale(pred_col, true_col):
        denom = float(avg_pred[pred_col]) if float(avg_pred[pred_col]) > 1e-8 else 1.0
        return float(np.clip(float(avg_true[true_col]) / denom, 0.65, 1.35))

    return {
        "kind": "scaled_poisson_match_odds",
        "home_scale": scale("p_home", "y_home"),
        "draw_scale": scale("p_draw", "y_draw"),
        "away_scale": scale("p_away", "y_away"),
    }


def predict_match_odds_probabilities(model: dict, goals_model: dict, league: str, home_team: str, away_team: str) -> dict:
    dist = predict_fixture_distribution(goals_model, league=league, home_team=home_team, away_team=away_team)
    raw = np.array([
        float(dist["match_odds_home"]) * float(model.get("home_scale", 1.0)),
        float(dist["match_odds_draw"]) * float(model.get("draw_scale", 1.0)),
        float(dist["match_odds_away"]) * float(model.get("away_scale", 1.0)),
    ], dtype=float)
    raw = np.clip(raw, 1e-8, None)
    norm = raw / raw.sum()

    draw = float(np.clip(norm[1], 0.05, 0.42))
    residual = max(1.0 - draw, 1e-8)
    home_away = norm[[0, 2]]
    home_away = home_away / home_away.sum()
    home = float(residual * home_away[0])
    away = float(residual * home_away[1])

    return {
        "match_odds_home": home,
        "match_odds_draw": draw,
        "match_odds_away": away,
        "draw_no_bet_home": home / max(home + away, 1e-8),
        "draw_no_bet_away": away / max(home + away, 1e-8),
    }


def save_match_odds_model(model: dict, path: str | Path) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(model, ensure_ascii=False, indent=2), encoding="utf-8")


def load_match_odds_model(path: str | Path) -> dict:
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"No existe match_odds model: {path}")
    return json.loads(path.read_text(encoding="utf-8"))
