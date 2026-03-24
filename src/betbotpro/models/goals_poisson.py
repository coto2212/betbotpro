from __future__ import annotations

import json
import math
import re
import unicodedata
from pathlib import Path

import numpy as np
import pandas as pd


def _norm_name(text: str) -> str:
    text = str(text or "").strip().lower()
    text = unicodedata.normalize("NFKD", text)
    text = "".join(ch for ch in text if not unicodedata.combining(ch))
    text = re.sub(r"[^a-z0-9]+", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def _poisson_pmf(lmbda: float, k: int) -> float:
    return math.exp(-lmbda) * (lmbda ** k) / math.factorial(k)


def _score_matrix(lambda_home: float, lambda_away: float, max_goals: int = 10) -> np.ndarray:
    hp = np.array([_poisson_pmf(lambda_home, i) for i in range(max_goals + 1)], dtype=float)
    ap = np.array([_poisson_pmf(lambda_away, i) for i in range(max_goals + 1)], dtype=float)
    mat = np.outer(hp, ap)
    s = mat.sum()
    if s > 0:
        mat = mat / s
    return mat


def _over_prob(mat: np.ndarray, line: float) -> float:
    threshold = int(math.floor(line + 1e-9))
    total = 0.0
    for i in range(mat.shape[0]):
        for j in range(mat.shape[1]):
            if i + j > threshold:
                total += mat[i, j]
    return float(total)


def _under_prob(mat: np.ndarray, line: float) -> float:
    threshold = int(math.floor(line + 1e-9))
    total = 0.0
    for i in range(mat.shape[0]):
        for j in range(mat.shape[1]):
            if i + j < threshold:
                total += mat[i, j]
    return float(total)


def _btts_yes_prob(mat: np.ndarray) -> float:
    total = 0.0
    for i in range(1, mat.shape[0]):
        for j in range(1, mat.shape[1]):
            total += mat[i, j]
    return float(total)


def _match_probs(mat: np.ndarray) -> tuple[float, float, float]:
    home = 0.0
    draw = 0.0
    away = 0.0
    for i in range(mat.shape[0]):
        for j in range(mat.shape[1]):
            if i > j:
                home += mat[i, j]
            elif i == j:
                draw += mat[i, j]
            else:
                away += mat[i, j]
    return float(home), float(draw), float(away)


def fit_goals_poisson_model(
    historical_df: pd.DataFrame,
    prior_weight: float = 8.0,
) -> dict:
    df = historical_df.copy()

    required = ["home", "away", "goals_home", "goals_away", "league"]
    missing = [c for c in required if c not in df.columns]
    if missing:
        raise ValueError(f"historical_df no tiene columnas requeridas: {missing}")

    df["home"] = df["home"].astype(str)
    df["away"] = df["away"].astype(str)
    df["league"] = df["league"].astype(str)
    df["home_norm"] = df["home"].map(_norm_name)
    df["away_norm"] = df["away"].map(_norm_name)

    df["goals_home"] = pd.to_numeric(df["goals_home"], errors="coerce").fillna(0.0)
    df["goals_away"] = pd.to_numeric(df["goals_away"], errors="coerce").fillna(0.0)

    league_rows = []
    for league, g in df.groupby("league"):
        league_rows.append(
            {
                "league": league,
                "home_avg": float(g["goals_home"].mean()),
                "away_avg": float(g["goals_away"].mean()),
                "total_avg": float((g["goals_home"] + g["goals_away"]).mean()),
                "matches": int(len(g)),
            }
        )
    league_df = pd.DataFrame(league_rows)

    global_home_avg = float(df["goals_home"].mean())
    global_away_avg = float(df["goals_away"].mean())
    global_total_avg = float((df["goals_home"] + df["goals_away"]).mean())


    team_rows = []

    # stats home
    home_stats = (
        df.groupby(["league", "home_norm"])
        .agg(
            home_matches=("home_norm", "size"),
            home_scored=("goals_home", "mean"),
            home_conceded=("goals_away", "mean"),
        )
        .reset_index()
    )

    away_stats = (
        df.groupby(["league", "away_norm"])
        .agg(
            away_matches=("away_norm", "size"),
            away_scored=("goals_away", "mean"),
            away_conceded=("goals_home", "mean"),
        )
        .reset_index()
    )

    merged = pd.merge(
        home_stats,
        away_stats,
        left_on=["league", "home_norm"],
        right_on=["league", "away_norm"],
        how="outer",
    )

    merged["team_norm"] = merged["home_norm"].combine_first(merged["away_norm"])
    merged = merged.drop(columns=["home_norm", "away_norm"])

    merged = merged.merge(league_df, on="league", how="left")

    for _, row in merged.iterrows():
        hm = float(row.get("home_matches", 0) or 0)
        am = float(row.get("away_matches", 0) or 0)

        home_scored = float(row.get("home_scored", row["home_avg"]) or row["home_avg"])
        home_conceded = float(row.get("home_conceded", row["away_avg"]) or row["away_avg"])
        away_scored = float(row.get("away_scored", row["away_avg"]) or row["away_avg"])
        away_conceded = float(row.get("away_conceded", row["home_avg"]) or row["home_avg"])

        shr_home_scored = (home_scored * hm + row["home_avg"] * prior_weight) / (hm + prior_weight)
        shr_home_conceded = (home_conceded * hm + row["away_avg"] * prior_weight) / (hm + prior_weight)
        shr_away_scored = (away_scored * am + row["away_avg"] * prior_weight) / (am + prior_weight)
        shr_away_conceded = (away_conceded * am + row["home_avg"] * prior_weight) / (am + prior_weight)

        team_rows.append(
            {
                "league": row["league"],
                "team_norm": row["team_norm"],
                "home_matches": int(hm),
                "away_matches": int(am),
                "home_attack_strength": float(shr_home_scored / max(row["home_avg"], 0.1)),
                "home_defense_strength": float(shr_home_conceded / max(row["away_avg"], 0.1)),
                "away_attack_strength": float(shr_away_scored / max(row["away_avg"], 0.1)),
                "away_defense_strength": float(shr_away_conceded / max(row["home_avg"], 0.1)),
            }
        )

    model = {
        "global_home_avg": global_home_avg,
        "global_away_avg": global_away_avg,
        "global_total_avg": global_total_avg,
        "prior_weight": float(prior_weight),
        "league_table": league_df.to_dict(orient="records"),
        "team_table": pd.DataFrame(team_rows).to_dict(orient="records"),
    }
    return model


def save_goals_poisson_model(model: dict, path: str | Path) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(model, ensure_ascii=False, indent=2), encoding="utf-8")


def load_goals_poisson_model(path: str | Path) -> dict:
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"No existe modelo goals_poisson: {path}")
    return json.loads(path.read_text(encoding="utf-8"))


def _league_row(model: dict, league: str) -> dict:
    for row in model.get("league_table", []):
        if str(row.get("league")) == str(league):
            return row
    return {
        "league": league,
        "home_avg": float(model["global_home_avg"]),
        "away_avg": float(model["global_away_avg"]),
        "total_avg": float(model["global_total_avg"]),
        "matches": 0,
    }


def _team_row(model: dict, league: str, team_name: str) -> dict:
    team_norm = _norm_name(team_name)
    for row in model.get("team_table", []):
        if str(row.get("league")) == str(league) and str(row.get("team_norm")) == team_norm:
            return row
    return {
        "league": league,
        "team_norm": team_norm,
        "home_attack_strength": 1.0,
        "home_defense_strength": 1.0,
        "away_attack_strength": 1.0,
        "away_defense_strength": 1.0,
        "home_matches": 0,
        "away_matches": 0,
    }


def predict_fixture_distribution(
    model: dict,
    league: str,
    home_team: str,
    away_team: str,
    max_goals: int = 10,
) -> dict:
    league_row = _league_row(model, league)
    home_row = _team_row(model, league, home_team)
    away_row = _team_row(model, league, away_team)

    params = model.get("variant_params", {}) if isinstance(model, dict) else {}
    home_advantage = float(params.get("home_advantage", 1.0))
    total_goals_scale = float(params.get("total_goals_scale", 1.0))

    lambda_home = (
        float(league_row["home_avg"])
        * float(home_row["home_attack_strength"])
        * float(away_row["away_defense_strength"])
        * home_advantage
        * total_goals_scale
    )
    lambda_away = (
        float(league_row["away_avg"])
        * float(away_row["away_attack_strength"])
        * float(home_row["home_defense_strength"])
        * total_goals_scale
    )

    lambda_home = float(np.clip(lambda_home, 0.20, 3.80))
    lambda_away = float(np.clip(lambda_away, 0.20, 3.20))

    mat = _score_matrix(lambda_home, lambda_away, max_goals=max_goals)
    home_prob, draw_prob, away_prob = _match_probs(mat)

    return {
        "lambda_home": lambda_home,
        "lambda_away": lambda_away,
        "matrix": mat,
        "match_odds_home": home_prob,
        "match_odds_draw": draw_prob,
        "match_odds_away": away_prob,
        "btts_yes": _btts_yes_prob(mat),
        "goals_ou_over_2_5": _over_prob(mat, 2.5),
        "goals_ou_under_2_5": _under_prob(mat, 2.5),
        "goals_ou_over_3_5": _over_prob(mat, 3.5),
        "goals_ou_under_3_5": _under_prob(mat, 3.5),
        "goals_ou_over_4_5": _over_prob(mat, 4.5),
        "goals_ou_under_4_5": _under_prob(mat, 4.5),
    }


def predict_market_probability(
    model: dict,
    league: str,
    home_team: str,
    away_team: str,
    market_id: str,
) -> float:
    dist = predict_fixture_distribution(model, league, home_team, away_team)
    if market_id in dist:
        return float(np.clip(dist[market_id], 0.02, 0.98))
    return 0.50