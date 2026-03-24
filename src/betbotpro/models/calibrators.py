from __future__ import annotations

import json
from pathlib import Path
from typing import Iterable

import numpy as np
import pandas as pd
from sklearn.isotonic import IsotonicRegression
from sklearn.linear_model import LogisticRegression

from betbotpro.markets.registry import build_market_registry
from betbotpro.markets.targets import build_target_for_market_row
from betbotpro.validation.market_evaluator import _heuristic_probability


def _clip_probs(values, eps: float = 1e-6) -> np.ndarray:
    arr = np.asarray(values, dtype=float)
    return np.clip(arr, eps, 1.0 - eps)


def _fit_sigmoid(y_true: Iterable[float], y_prob: Iterable[float]) -> dict:
    y_true = np.asarray(list(y_true), dtype=int)
    x = _clip_probs(y_prob)
    logits = np.log(x / (1.0 - x)).reshape(-1, 1)

    if len(np.unique(y_true)) < 2:
        return {"kind": "identity"}

    model = LogisticRegression(solver="lbfgs", random_state=42)
    model.fit(logits, y_true)
    return {"kind": "sigmoid", "coef": float(model.coef_[0][0]), "intercept": float(model.intercept_[0])}


def _fit_isotonic(y_true: Iterable[float], y_prob: Iterable[float]) -> dict:
    y_true = np.asarray(list(y_true), dtype=float)
    x = _clip_probs(y_prob)
    if len(np.unique(y_true)) < 2:
        return {"kind": "identity"}
    iso = IsotonicRegression(y_min=0.0, y_max=1.0, out_of_bounds="clip")
    iso.fit(x, y_true)
    return {
        "kind": "isotonic",
        "x_thresholds": [float(v) for v in iso.X_thresholds_],
        "y_thresholds": [float(v) for v in iso.y_thresholds_],
    }


def apply_calibration(probabilities, calibrator: dict | None) -> np.ndarray:
    probs = _clip_probs(probabilities)
    if not calibrator or calibrator.get("kind") in {None, "identity"}:
        return probs

    kind = calibrator.get("kind")
    if kind == "sigmoid":
        coef = float(calibrator.get("coef", 1.0))
        intercept = float(calibrator.get("intercept", 0.0))
        logits = np.log(probs / (1.0 - probs))
        out = 1.0 / (1.0 + np.exp(-(coef * logits + intercept)))
        return _clip_probs(out)

    if kind == "isotonic":
        xp = np.asarray(calibrator.get("x_thresholds", []), dtype=float)
        fp = np.asarray(calibrator.get("y_thresholds", []), dtype=float)
        if len(xp) < 2 or len(fp) < 2:
            return probs
        out = np.interp(probs, xp, fp, left=fp[0], right=fp[-1])
        return _clip_probs(out)

    return probs


def fit_market_calibrators(historical_df: pd.DataFrame, method: str = "sigmoid") -> dict:
    registry = pd.DataFrame(build_market_registry())
    calibrators: dict[str, dict] = {}
    for _, market_row in registry.iterrows():
        y_true = build_target_for_market_row(historical_df, market_row).astype(int).to_numpy()
        y_prob = np.asarray(_heuristic_probability(historical_df, market_row), dtype=float)
        if len(y_true) < 50:
            calibrators[str(market_row["market_id"])] = {"kind": "identity"}
            continue
        cal = _fit_isotonic(y_true, y_prob) if method == "isotonic" else _fit_sigmoid(y_true, y_prob)
        cal["method"] = method
        calibrators[str(market_row["market_id"])] = cal
    return {"method": method, "markets": calibrators}


def save_calibrators(calibrators: dict, path: str | Path) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(calibrators, ensure_ascii=False, indent=2), encoding="utf-8")


def load_calibrators(path: str | Path) -> dict:
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"No existe calibrators.json: {path}")
    return json.loads(path.read_text(encoding="utf-8"))


def calibrate_market_probability(probability: float, market_id: str, calibrators: dict | None) -> float:
    if calibrators is None:
        return float(_clip_probs([probability])[0])
    market_cal = calibrators.get("markets", {}).get(str(market_id))
    return float(apply_calibration([probability], market_cal)[0])
