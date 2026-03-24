from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd


def fit_corners_model(historical_df: pd.DataFrame) -> dict:
    required = ["league", "corners_home", "corners_away"]
    missing = [c for c in required if c not in historical_df.columns]
    if missing:
        raise ValueError(f"historical_df no tiene columnas requeridas: {missing}")
    df = historical_df.copy()
    df["corners_home"] = pd.to_numeric(df["corners_home"], errors="coerce").fillna(0.0)
    df["corners_away"] = pd.to_numeric(df["corners_away"], errors="coerce").fillna(0.0)
    rows = []
    for league, g in df.groupby("league"):
        rows.append({
            "league": league,
            "home_avg": float(g["corners_home"].mean()),
            "away_avg": float(g["corners_away"].mean()),
            "total_avg": float((g["corners_home"] + g["corners_away"]).mean()),
            "matches": int(len(g)),
        })
    global_total = float((df["corners_home"] + df["corners_away"]).mean())
    return {"global_total_avg": global_total, "league_table": rows}


def predict_corners_total_mean(model: dict, league: str) -> float:
    for row in model.get("league_table", []):
        if str(row.get("league")) == str(league):
            return float(row.get("total_avg", model.get("global_total_avg", 10.0)))
    return float(model.get("global_total_avg", 10.0))


def save_corners_model(model: dict, path: str | Path) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(model, ensure_ascii=False, indent=2), encoding="utf-8")


def load_corners_model(path: str | Path) -> dict:
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"No existe corners model: {path}")
    return json.loads(path.read_text(encoding="utf-8"))
