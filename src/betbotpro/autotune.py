from __future__ import annotations

import json
import math
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Iterable

import numpy as np
import pandas as pd


def _df_to_table(df: pd.DataFrame) -> str:
    try:
        return df.to_markdown(index=False)
    except Exception:
        if df.empty:
            return "(sin datos)"
        return df.to_csv(index=False)

from betbotpro.markets.registry import build_market_registry
from betbotpro.markets.targets import build_target_for_market_row
from betbotpro.models.calibrators import (
    _fit_isotonic,
    _fit_sigmoid,
    apply_calibration,
)
from betbotpro.models.corners_ml import fit_corners_model, predict_corners_total_mean
from betbotpro.models.goals_poisson import fit_goals_poisson_model, predict_fixture_distribution
from betbotpro.models.match_odds_model import fit_match_odds_model, predict_match_odds_probabilities
from betbotpro.validation.metrics import summarize_binary_metrics
from betbotpro.validation.walkforward import build_walkforward_windows, split_window


@dataclass(frozen=True)
class GoalsVariant:
    name: str
    prior_weight: float
    home_advantage: float
    total_goals_scale: float


GOALS_VARIANTS: tuple[GoalsVariant, ...] = (
    GoalsVariant("balanced", prior_weight=8.0, home_advantage=1.00, total_goals_scale=1.00),
    GoalsVariant("defensive", prior_weight=12.0, home_advantage=0.98, total_goals_scale=0.95),
    GoalsVariant("aggressive", prior_weight=6.0, home_advantage=1.03, total_goals_scale=1.06),
)

CALIBRATION_METHODS: tuple[str, ...] = ("identity", "sigmoid", "isotonic")


def _build_policy_grid() -> tuple[dict, ...]:
    rows: list[dict] = []
    market_scopes = ("goals_ou_under_2_5", "all", "goals_ou_over_2_5")
    for market_scope in market_scopes:
        for min_edge in (0.000, 0.005, 0.010, 0.015, 0.020):
            for min_ev in (0.000, 0.005, 0.010, 0.015, 0.020):
                for min_model_prob in (0.42, 0.46, 0.50, 0.54, 0.58):
                    for min_odds in (1.35, 1.55, 1.70):
                        for max_odds in (2.20, 2.60, 2.80, 3.20):
                            if min_odds >= max_odds:
                                continue
                            for min_market_roi in (-0.05, -0.03, 0.00, 0.03):
                                for max_picks_per_window in (20, 12, 8, 6):
                                    rows.append({
                                        "name": f"{market_scope}_e{min_edge:+.3f}_v{min_ev:+.3f}_p{min_model_prob:.2f}_o{min_odds:.2f}-{max_odds:.1f}_mr{min_market_roi:+.2f}_w{max_picks_per_window}",
                                        "market_scope": market_scope,
                                        "min_edge": float(min_edge),
                                        "min_ev": float(min_ev),
                                        "min_model_prob": float(min_model_prob),
                                        "min_odds": float(min_odds),
                                        "max_odds": float(max_odds),
                                        "min_market_roi": float(min_market_roi),
                                        "max_picks_per_window": max_picks_per_window,
                                    })
    rows.extend([
        {"name": "all_balanced_capture", "market_scope": "all", "min_edge": 0.000, "min_ev": 0.000, "min_model_prob": 0.42, "min_odds": 1.30, "max_odds": 3.40, "min_market_roi": -0.03, "max_picks_per_window": 20},
        {"name": "over25_sharp", "market_scope": "goals_ou_over_2_5", "min_edge": 0.010, "min_ev": 0.010, "min_model_prob": 0.44, "min_odds": 1.35, "max_odds": 3.40, "min_market_roi": -0.03, "max_picks_per_window": 12},
        {"name": "under25_sharp", "market_scope": "goals_ou_under_2_5", "min_edge": 0.010, "min_ev": 0.010, "min_model_prob": 0.44, "min_odds": 1.35, "max_odds": 3.40, "min_market_roi": -0.03, "max_picks_per_window": 12},
    ])
    deduped: dict[str, dict] = {}
    for row in rows:
        deduped[row["name"]] = row
    return tuple(deduped.values())


POLICY_GRID: tuple[dict, ...] = _build_policy_grid()


def _clip_probs(values: Iterable[float], eps: float = 1e-6) -> np.ndarray:
    arr = np.asarray(list(values), dtype=float)
    return np.clip(arr, eps, 1.0 - eps)


def _poisson_pmf(lmbda: float, k: int) -> float:
    return math.exp(-lmbda) * (lmbda ** k) / math.factorial(k)


def _poisson_over_prob(mean: float, line: float, max_total: int = 30) -> float:
    threshold = int(math.floor(float(line) + 1e-9))
    probs = np.array([_poisson_pmf(mean, i) for i in range(max_total + 1)], dtype=float)
    probs = probs / probs.sum()
    return float(probs[(threshold + 1) :].sum())


def _poisson_under_prob(mean: float, line: float, max_total: int = 30) -> float:
    threshold = int(math.floor(float(line) + 1e-9))
    probs = np.array([_poisson_pmf(mean, i) for i in range(max_total + 1)], dtype=float)
    probs = probs / probs.sum()
    return float(probs[:threshold].sum())


def _fit_goals_variant(historical_df: pd.DataFrame, variant: GoalsVariant) -> dict:
    model = fit_goals_poisson_model(historical_df, prior_weight=variant.prior_weight)
    model["variant_name"] = variant.name
    model["variant_params"] = {
        "prior_weight": variant.prior_weight,
        "home_advantage": variant.home_advantage,
        "total_goals_scale": variant.total_goals_scale,
    }
    return model


def _probability_for_market(
    market_row: pd.Series,
    goals_model: dict,
    match_odds_model: dict,
    corners_model: dict,
    row: pd.Series,
) -> float:
    market_id = str(market_row["market_id"])
    family = str(market_row["family"])
    selection_key = str(market_row["selection_key"])
    line = market_row.get("line", np.nan)

    if family in {"goals_ou", "btts"}:
        dist = predict_fixture_distribution(
            goals_model,
            league=str(row["league"]),
            home_team=str(row["home"]),
            away_team=str(row["away"]),
        )
        if family == "btts":
            return float(dist.get("btts_yes", 0.5))
        threshold = float(line)
        over_prob = float(dist.get(f"goals_ou_over_{str(threshold).replace('.', '_')}", np.nan))
        if np.isnan(over_prob):
            over_prob = 0.5
            mat = dist.get("matrix")
            if mat is not None:
                over_prob = float(sum(mat[i, j] for i in range(mat.shape[0]) for j in range(mat.shape[1]) if i + j > int(math.floor(threshold + 1e-9))))
        return float(over_prob if selection_key == "over" else 1.0 - over_prob)

    if family in {"match_odds", "draw_no_bet"}:
        probs = predict_match_odds_probabilities(
            match_odds_model,
            goals_model,
            league=str(row["league"]),
            home_team=str(row["home"]),
            away_team=str(row["away"]),
        )
        return float(probs.get(market_id, 0.5))

    if family == "corners_ou":
        mean_total = float(predict_corners_total_mean(corners_model, str(row["league"])))
        if selection_key == "over":
            return _poisson_over_prob(mean_total, float(line))
        return _poisson_under_prob(mean_total, float(line))

    return 0.5


def _odds_candidates_for_market(market_id: str) -> list[str]:
    mapping = {
        "goals_ou_over_2_5": ["Avg>2.5", "B365>2.5", "P>2.5"],
        "goals_ou_under_2_5": ["Avg<2.5", "B365<2.5", "P<2.5"],
    }
    return mapping.get(market_id, [])


def _pick_odds_value(row: pd.Series, market_id: str) -> float | None:
    for col in _odds_candidates_for_market(market_id):
        odds = pd.to_numeric(row.get(col), errors="coerce")
        if pd.notna(odds) and float(odds) > 1.01:
            return float(odds)
    return None


def _market_supports_profit_eval(market_id: str) -> bool:
    return len(_odds_candidates_for_market(market_id)) > 0


def _fixture_key_from_frame(df: pd.DataFrame) -> pd.Series:
    parts = [
        df.get("date", pd.Series("", index=df.index)).astype(str),
        df.get("league", pd.Series("", index=df.index)).astype(str),
        df.get("home", pd.Series("", index=df.index)).astype(str),
        df.get("away", pd.Series("", index=df.index)).astype(str),
    ]
    return parts[0] + "|" + parts[1] + "|" + parts[2] + "|" + parts[3]


def _objective_score(summary: dict) -> float:
    profit = float(summary.get("profit", 0.0))
    roi = float(summary.get("roi", 0.0))
    consistency = float(summary.get("positive_window_rate", 0.0))
    picks = float(summary.get("picks", 0.0))
    max_drawdown = abs(float(summary.get("max_drawdown", 0.0)))
    brier = float(summary.get("brier", 0.25))
    cal = float(summary.get("calibration_error", 0.10))
    sample_penalty = 0.0 if picks >= 40 else (40 - picks) * 0.01
    return (
        roi * 100.0
        + profit * 0.08
        + consistency * 12.0
        + max(min(picks, 120.0), 0.0) * 0.02
        - max_drawdown * 0.05
        - brier * 25.0
        - cal * 20.0
        - sample_penalty
    )


def _compute_drawdown(pnl: pd.Series) -> float:
    if pnl.empty:
        return 0.0
    equity = pnl.cumsum()
    running_max = equity.cummax()
    drawdown = equity - running_max
    return float(drawdown.min())


def _calibration_dict(method: str, y_true: np.ndarray, y_prob: np.ndarray) -> dict:
    if method == "identity":
        return {"kind": "identity", "method": method}
    if method == "sigmoid":
        cal = _fit_sigmoid(y_true, y_prob)
    else:
        cal = _fit_isotonic(y_true, y_prob)
    cal["method"] = method
    return cal


def _summarize_policy_predictions(predictions_df: pd.DataFrame) -> dict:
    if predictions_df.empty:
        return {
            "picks": 0,
            "wins": 0,
            "profit": 0.0,
            "stake": 0.0,
            "roi": 0.0,
            "hit_rate": 0.0,
            "max_drawdown": 0.0,
            "positive_window_rate": 0.0,
            "window_coverage": 0.0,
            "market_count": 0,
            "avg_odds": 0.0,
            "avg_model_prob": 0.0,
        }
    picks = int(len(predictions_df))
    wins = int(predictions_df["won"].sum())
    profit = float(predictions_df["profit"].sum())
    stake = float(predictions_df["stake"].sum())
    roi = profit / stake if stake > 0 else 0.0
    hit = wins / picks if picks else 0.0
    max_dd = _compute_drawdown(predictions_df["profit"])
    window_summary = predictions_df.groupby("window_id")["profit"].sum()
    total_windows = int(predictions_df["window_id"].nunique())
    positive_windows = int((window_summary > 0).sum()) if len(window_summary) else 0
    pos_rate = float(positive_windows / total_windows) if total_windows else 0.0
    return {
        "picks": picks,
        "wins": wins,
        "profit": profit,
        "stake": stake,
        "roi": roi,
        "hit_rate": hit,
        "max_drawdown": max_dd,
        "positive_window_rate": pos_rate,
        "window_coverage": float(total_windows),
        "market_count": int(predictions_df["market_id"].nunique()) if "market_id" in predictions_df.columns else 0,
        "avg_odds": float(predictions_df["odds"].mean()) if "odds" in predictions_df.columns else 0.0,
        "avg_model_prob": float(predictions_df["model_prob"].mean()) if "model_prob" in predictions_df.columns else 0.0,
    }


def _policy_pick_frame(scored_df: pd.DataFrame, policy: dict) -> pd.DataFrame:
    if scored_df.empty:
        return pd.DataFrame()
    df = scored_df.copy()
    market_scope = str(policy.get("market_scope", "all"))
    if market_scope != "all":
        df = df[df["market_id"] == market_scope].copy()
    min_odds = float(policy.get("min_odds", 1.01))
    df = df[(df["odds"] >= min_odds) & (df["odds"] <= float(policy["max_odds"]))].copy()
    df = df[(df["edge"] >= float(policy["min_edge"])) & (df["ev"] >= float(policy["min_ev"]))].copy()
    df = df[df["model_prob"] >= float(policy["min_model_prob"])].copy()
    if "market_roi" in df.columns and "min_market_roi" in policy:
        df = df[df["market_roi"].fillna(0.0) >= float(policy["min_market_roi"])].copy()
    if df.empty:
        return df
    df["selection_score"] = (
        (df["ev"] * 0.48)
        + (df["edge"] * 0.24)
        + (df["market_roi"] * 0.14)
        + (df["positive_window_rate"] * 0.08)
        + ((1.0 - df["brier"]) * 0.08)
        - (df["calibration_error"] * 0.08)
        + ((1.0 / df["odds"]) * 0.04)
    )
    df = df.sort_values(["window_id", "selection_score", "ev", "edge"], ascending=[True, False, False, False]).reset_index(drop=True)
    key_col = "fixture_key" if "fixture_key" in df.columns else None
    if key_col is not None:
        df = df.drop_duplicates(subset=["window_id", key_col], keep="first").reset_index(drop=True)
    cap = policy.get("max_picks_per_window")
    if cap is not None:
        df = (
            df.sort_values(["window_id", "selection_score", "ev", "edge"], ascending=[True, False, False, False])
            .groupby("window_id", group_keys=False)
            .head(int(cap))
            .reset_index(drop=True)
        )
    return df


def _policy_tiebreak_score(policy: dict, summary: dict) -> float:
    cap = policy.get("max_picks_per_window")
    cap_score = 0.0 if cap is None else max(0.0, (150.0 - float(cap)) * 0.01)
    market_scope = 0.12 if str(policy.get("market_scope", "all")) != "all" else 0.0
    return (
        float(policy.get("min_edge", 0.0)) * 8.0
        + float(policy.get("min_ev", 0.0)) * 8.0
        + float(policy.get("min_model_prob", 0.0)) * 1.8
        + float(policy.get("min_odds", 1.01)) * 0.08
        - float(policy.get("max_odds", 0.0)) * 0.04
        + float(policy.get("min_market_roi", 0.0)) * 0.6
        + cap_score
        + market_scope
        - abs(float(summary.get("max_drawdown", 0.0))) * 0.0005
    )


def _compact_policy_leaderboard(policy_df: pd.DataFrame) -> pd.DataFrame:
    if policy_df.empty:
        return policy_df.copy()
    compact = policy_df.sort_values(["objective_score", "roi", "profit", "picks", "tiebreak_score"], ascending=[False, False, False, False, False]).copy()
    compact["signature"] = compact.apply(lambda r: f"{int(r['picks'])}|{r['profit']:.4f}|{r['roi']:.6f}|{r['max_drawdown']:.4f}|{r['positive_window_rate']:.4f}", axis=1)
    compact = compact.drop_duplicates(subset=["signature"], keep="first").drop(columns=["signature"]).reset_index(drop=True)
    return compact


def _split_policy_train_holdout(policy_source_df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame, list[int]]:
    if policy_source_df.empty or "window_id" not in policy_source_df.columns:
        return policy_source_df.copy(), pd.DataFrame(), []
    window_ids = sorted(int(v) for v in pd.Series(policy_source_df["window_id"]).dropna().unique().tolist())
    holdout_n = max(2, int(math.ceil(len(window_ids) * 0.33)))
    holdout_n = min(holdout_n, max(1, len(window_ids) - 1))
    holdout_windows = window_ids[-holdout_n:]
    holdout_df = policy_source_df[policy_source_df["window_id"].isin(holdout_windows)].copy()
    train_df = policy_source_df[~policy_source_df["window_id"].isin(holdout_windows)].copy()
    return train_df, holdout_df, holdout_windows


def _build_league_breakdown(best_policy_picks: pd.DataFrame) -> pd.DataFrame:
    if best_policy_picks.empty or "league" not in best_policy_picks.columns:
        return pd.DataFrame(columns=["league", "picks", "wins", "profit", "stake", "avg_odds", "avg_model_prob", "roi"])
    out = best_policy_picks.groupby(["league"], as_index=False).agg(
        picks=("league", "size"),
        wins=("won", "sum"),
        profit=("profit", "sum"),
        stake=("stake", "sum"),
        avg_odds=("odds", "mean"),
        avg_model_prob=("model_prob", "mean"),
    )
    out["roi"] = np.where(out["stake"] > 0, out["profit"] / out["stake"], 0.0)
    return out.sort_values(["profit", "roi", "picks"], ascending=[False, False, False]).reset_index(drop=True)


def _league_variant_candidates(train_picks: pd.DataFrame) -> list[dict]:
    base = [{"league_filter_mode": "all", "allowed_leagues": []}]
    if train_picks.empty or "league" not in train_picks.columns:
        return base
    league_df = _build_league_breakdown(train_picks)
    if league_df.empty:
        return base
    eligible = league_df[league_df["picks"] >= 4].copy()
    variants = list(base)
    if eligible.empty:
        return variants
    profitable = eligible[eligible["roi"] > 0].copy()
    strong = eligible[(eligible["roi"] >= 0.05) & (eligible["profit"] > 0)].copy()
    for name, frame in (("profitable", profitable), ("strong", strong)):
        leagues = frame["league"].astype(str).tolist()
        if leagues:
            variants.append({"league_filter_mode": name, "allowed_leagues": leagues})
    top_profit = eligible.sort_values(["profit", "roi", "picks"], ascending=[False, False, False]).head(5)
    if not top_profit.empty:
        variants.append({"league_filter_mode": "top_profit_5", "allowed_leagues": top_profit["league"].astype(str).tolist()})
    top_roi = eligible.sort_values(["roi", "profit", "picks"], ascending=[False, False, False]).head(4)
    if not top_roi.empty:
        variants.append({"league_filter_mode": "top_roi_4", "allowed_leagues": top_roi["league"].astype(str).tolist()})
    dedup = {}
    for item in variants:
        key = (item["league_filter_mode"], tuple(sorted(item["allowed_leagues"])))
        dedup[key] = item
    return list(dedup.values())


def _apply_league_filter(df: pd.DataFrame, allowed_leagues: list[str] | tuple[str, ...] | None) -> pd.DataFrame:
    if df.empty or not allowed_leagues or "league" not in df.columns:
        return df.copy()
    allowed = {str(x) for x in allowed_leagues if str(x)}
    if not allowed:
        return df.copy()
    return df[df["league"].astype(str).isin(allowed)].copy()


def _league_filter_tiebreak(allowed_leagues: list[str] | tuple[str, ...] | None) -> float:
    if not allowed_leagues:
        return 0.0
    return max(0.0, 0.3 - (len(list(allowed_leagues)) * 0.02))


def _diagnose_policy_behavior(policy_source_df: pd.DataFrame, best_policy: dict, best_policy_picks: pd.DataFrame, policy_df: pd.DataFrame, holdout_windows: list[int] | None = None) -> tuple[dict, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    diag: dict = {"best_policy": dict(best_policy)}
    stages = []
    df = policy_source_df.copy()
    stages.append({"stage": "base_profit_candidates", "rows": int(len(df))})
    if not df.empty:
        market_scope = str(best_policy.get("market_scope", "all"))
        if market_scope != "all":
            stages.append({"stage": "market_scope", "rows": int(len(df[df['market_id'] == market_scope]))})
            df = df[df["market_id"] == market_scope].copy()
        min_odds = float(best_policy.get("min_odds", 1.01))
        stages.append({"stage": "min_odds<=odds<=max_odds", "rows": int(len(df[(df['odds'] >= min_odds) & (df['odds'] <= float(best_policy['max_odds']))]))})
        df1 = df[(df["odds"] >= min_odds) & (df["odds"] <= float(best_policy["max_odds"]))].copy()
        stages.append({"stage": "edge>=min_edge", "rows": int(len(df1[df1['edge'] >= float(best_policy['min_edge'])]))})
        df2 = df1[df1["edge"] >= float(best_policy["min_edge"])].copy()
        stages.append({"stage": "ev>=min_ev", "rows": int(len(df2[df2['ev'] >= float(best_policy['min_ev'])]))})
        df3 = df2[df2["ev"] >= float(best_policy["min_ev"])].copy()
        stages.append({"stage": "model_prob>=min_model_prob", "rows": int(len(df3[df3['model_prob'] >= float(best_policy['min_model_prob'])]))})
        df4 = df3[df3["model_prob"] >= float(best_policy["min_model_prob"])].copy()
        if "market_roi" in df4.columns:
            stages.append({"stage": "market_roi>=min_market_roi", "rows": int(len(df4[df4['market_roi'] >= float(best_policy.get('min_market_roi', -1.0))]))})
    diag["filter_path"] = stages
    diag["leaderboard_rows"] = int(len(policy_df))
    nonzero = policy_df[policy_df["picks"] > 0].copy() if not policy_df.empty else pd.DataFrame()
    diag["nonzero_policy_rows"] = int(len(nonzero))
    if not nonzero.empty:
        diag["best_positive_profit_policies"] = nonzero[nonzero["profit"] > 0].shape[0]
        diag["median_nonzero_roi"] = float(nonzero["roi"].median())
        diag["median_nonzero_picks"] = float(nonzero["picks"].median())
    else:
        diag["best_positive_profit_policies"] = 0
        diag["median_nonzero_roi"] = 0.0
        diag["median_nonzero_picks"] = 0.0

    breakdown_market = pd.DataFrame()
    breakdown_odds = pd.DataFrame()
    breakdown_league = pd.DataFrame()
    if not best_policy_picks.empty:
        breakdown_market = best_policy_picks.groupby(["market_id"], as_index=False).agg(
            picks=("market_id", "size"),
            wins=("won", "sum"),
            profit=("profit", "sum"),
            stake=("stake", "sum"),
            avg_odds=("odds", "mean"),
            avg_model_prob=("model_prob", "mean"),
        )
        breakdown_market["roi"] = np.where(breakdown_market["stake"] > 0, breakdown_market["profit"] / breakdown_market["stake"], 0.0)
        breakdown_market = breakdown_market.sort_values(["profit", "roi", "picks"], ascending=[False, False, False]).reset_index(drop=True)

        bins = pd.cut(best_policy_picks["odds"], bins=[1.0, 1.4, 1.7, 2.1, 2.6, 3.2, 4.2, 6.0], include_lowest=True)
        breakdown_odds = best_policy_picks.assign(odds_bucket=bins.astype(str)).groupby("odds_bucket", as_index=False).agg(
            picks=("odds_bucket", "size"),
            wins=("won", "sum"),
            profit=("profit", "sum"),
            stake=("stake", "sum"),
            avg_odds=("odds", "mean"),
            avg_model_prob=("model_prob", "mean"),
        )
        breakdown_odds["roi"] = np.where(breakdown_odds["stake"] > 0, breakdown_odds["profit"] / breakdown_odds["stake"], 0.0)
        breakdown_odds = breakdown_odds.sort_values(["avg_odds"]).reset_index(drop=True)

        breakdown_league = _build_league_breakdown(best_policy_picks)
        holdout_mask = best_policy_picks["window_id"].isin(holdout_windows or []) if "window_id" in best_policy_picks.columns else pd.Series(False, index=best_policy_picks.index)
        holdout_df = best_policy_picks[holdout_mask].copy()
        train_df = best_policy_picks[~holdout_mask].copy()
        diag["best_policy_summary"] = {
            "picks": int(len(best_policy_picks)),
            "profit": float(best_policy_picks["profit"].sum()),
            "stake": float(best_policy_picks["stake"].sum()),
            "roi": float(best_policy_picks["profit"].sum() / best_policy_picks["stake"].sum()) if float(best_policy_picks["stake"].sum()) > 0 else 0.0,
            "markets": int(best_policy_picks["market_id"].nunique()),
            "avg_odds": float(best_policy_picks["odds"].mean()),
            "holdout_windows": list(holdout_windows or []),
            "train_picks": int(len(train_df)),
            "holdout_picks": int(len(holdout_df)),
            "holdout_profit": float(holdout_df["profit"].sum()) if not holdout_df.empty else 0.0,
            "holdout_roi": float(holdout_df["profit"].sum() / holdout_df["stake"].sum()) if not holdout_df.empty and float(holdout_df["stake"].sum()) > 0 else 0.0,
        }
    else:
        diag["best_policy_summary"] = {"picks": 0, "profit": 0.0, "stake": 0.0, "roi": 0.0, "markets": 0, "avg_odds": 0.0, "holdout_windows": list(holdout_windows or []), "train_picks": 0, "holdout_picks": 0, "holdout_profit": 0.0, "holdout_roi": 0.0}
    return diag, breakdown_market, breakdown_odds, breakdown_league


def run_autotune(
    historical_df: pd.DataFrame,
    out_dir: Path,
    progress: Callable[..., None] | None = None,
) -> dict:
    out_dir = Path(out_dir)
    registry = pd.DataFrame(build_market_registry())
    windows = build_walkforward_windows(historical_df)
    if not windows:
        raise ValueError("No hay suficientes datos para construir ventanas walk-forward")

    per_market_predictions: list[dict] = []

    if progress is not None:
        progress("walkforward_windows", current=0, total=len(windows), extra={"markets": len(registry)})

    for window_id, window in enumerate(windows, start=1):
        train_df, valid_df = split_window(historical_df, window)
        if train_df.empty or valid_df.empty:
            continue

        variant_models = {}
        variant_prediction_frames = {}
        if progress is not None:
            progress("window", current=window_id, total=len(windows), extra={"train_rows": len(train_df), "valid_rows": len(valid_df)})
        for variant in GOALS_VARIANTS:
            goals_model = _fit_goals_variant(train_df, variant)
            match_model = fit_match_odds_model(train_df, goals_model)
            corners_model = fit_corners_model(train_df)
            variant_models[variant.name] = (goals_model, match_model, corners_model)

            rows = []
            for _, row in valid_df.iterrows():
                dist = predict_fixture_distribution(
                    goals_model,
                    league=str(row["league"]),
                    home_team=str(row["home"]),
                    away_team=str(row["away"]),
                )
                match_probs = predict_match_odds_probabilities(
                    match_model,
                    goals_model,
                    league=str(row["league"]),
                    home_team=str(row["home"]),
                    away_team=str(row["away"]),
                )
                corners_mean = float(predict_corners_total_mean(corners_model, str(row["league"])))
                rows.append({
                    "date": row.get("date"),
                    "league": row.get("league"),
                    "home": row.get("home"),
                    "away": row.get("away"),
                    "fixture_key": f"{row.get('date')}|{row.get('league')}|{row.get('home')}|{row.get('away')}",
                    "dist": dist,
                    "match_probs": match_probs,
                    "corners_mean": corners_mean,
                    "raw_row": row.to_dict(),
                })
            variant_prediction_frames[variant.name] = pd.DataFrame(rows)

        for _, market_row in registry.iterrows():
            market_id = str(market_row["market_id"])
            y_true = []
            raw_predictions_by_variant = {variant.name: [] for variant in GOALS_VARIANTS}
            payload_rows = []

            for _, row in valid_df.iterrows():
                target_series = build_target_for_market_row(pd.DataFrame([row]), market_row)
                target = target_series.iloc[0] if hasattr(target_series, "iloc") else target_series
                if pd.isna(target):
                    continue
                target_int = int(target)
                y_true.append(target_int)

                row_payload = {"date": row.get("date"), "league": row.get("league"), "home": row.get("home"), "away": row.get("away")}
                for variant in GOALS_VARIANTS:
                    goals_model, match_model, corners_model = variant_models[variant.name]
                    prob = _probability_for_market(market_row, goals_model, match_model, corners_model, row)
                    prob = float(np.clip(prob, 1e-6, 1.0 - 1e-6))
                    raw_predictions_by_variant[variant.name].append(prob)
                    row_payload[f"prob_{variant.name}"] = prob
                row_payload["y_true"] = target_int
                row_payload["window_id"] = window_id
                row_payload["fixture_key"] = f"{row.get('date')}|{row.get('league')}|{row.get('home')}|{row.get('away')}"
                row_payload["source_row"] = row.to_dict()
                payload_rows.append(row_payload)

            if not y_true:
                continue

            y_true_arr = np.asarray(y_true, dtype=int)
            best_variant_name = "balanced"
            best_variant_prob = _clip_probs(raw_predictions_by_variant[best_variant_name])
            best_variant_brier = float(np.mean((best_variant_prob - y_true_arr) ** 2))
            for variant_name, probs in raw_predictions_by_variant.items():
                probs_arr = _clip_probs(probs)
                brier = float(np.mean((probs_arr - y_true_arr) ** 2))
                if brier < best_variant_brier:
                    best_variant_name = variant_name
                    best_variant_prob = probs_arr
                    best_variant_brier = brier

            base_metrics = summarize_binary_metrics(y_true_arr, best_variant_prob)
            best_calibration = {"kind": "identity", "method": "identity"}
            best_cal_metrics = None
            best_calibrated_prob = best_variant_prob
            for method in CALIBRATION_METHODS:
                cal_dict = _calibration_dict(method, y_true_arr, best_variant_prob)
                calibrated_raw = apply_calibration(pd.Series(best_variant_prob), cal_dict)
                calibrated = _clip_probs(np.asarray(calibrated_raw, dtype=float))
                metrics = summarize_binary_metrics(y_true_arr, calibrated)
                if best_cal_metrics is None or metrics["brier"] < best_cal_metrics["brier"]:
                    best_calibration = cal_dict
                    best_cal_metrics = metrics
                    best_calibrated_prob = calibrated

            market_preds_df = pd.DataFrame(payload_rows)
            market_preds_df["market_id"] = market_id
            market_preds_df["family"] = market_row["family"]
            market_preds_df["selection_key"] = market_row["selection_key"]
            market_preds_df["line"] = market_row.get("line")
            market_preds_df["variant_name"] = best_variant_name
            market_preds_df["calibration_method"] = best_calibration["method"]
            market_preds_df["y_true"] = y_true_arr
            market_preds_df["raw_model_prob"] = best_variant_prob
            market_preds_df["model_prob"] = best_calibrated_prob
            market_preds_df["brier_window"] = float(best_cal_metrics["brier"] if best_cal_metrics else base_metrics["brier"])
            market_preds_df["calibration_error_window"] = float(best_cal_metrics["calibration_error"] if best_cal_metrics else base_metrics["calibration_error"])
            per_market_predictions.extend(market_preds_df.to_dict(orient="records"))

    if progress is not None:
        progress("walkforward_windows", current=len(windows), total=len(windows), extra={"prediction_rows": len(per_market_predictions)})

    predictions_df = pd.DataFrame(per_market_predictions)
    if predictions_df.empty:
        raise ValueError("Autotune no generó predicciones walk-forward")

    market_rows: list[dict] = []
    picks_for_policy = []

    for market_id, g in predictions_df.groupby("market_id"):
        metrics = summarize_binary_metrics(g["y_true"], g["model_prob"])
        window_brier = g.groupby("window_id")["brier_window"].mean()
        variant_counts = g["variant_name"].value_counts(dropna=False)
        calibration_counts = g["calibration_method"].value_counts(dropna=False)
        support_profit = _market_supports_profit_eval(market_id)
        market_profit_df = pd.DataFrame()

        if support_profit:
            tmp = g.copy()
            tmp["odds"] = [_pick_odds_value(pd.Series(row.get("source_row", {})), market_id) for _, row in tmp.iterrows()]
            tmp = tmp.dropna(subset=["odds"]).copy()
            if not tmp.empty:
                tmp["implied_prob"] = 1.0 / tmp["odds"]
                tmp["edge"] = tmp["model_prob"] - tmp["implied_prob"]
                tmp["ev"] = (tmp["model_prob"] * tmp["odds"]) - 1.0
                tmp["fixture_key"] = tmp.get("fixture_key", _fixture_key_from_frame(tmp))
                tmp["stake"] = np.clip(1.5 + (tmp["ev"] * 12.0) + (tmp["edge"] * 8.0), 1.0, 4.0)
                tmp["won"] = tmp["y_true"].astype(int)
                tmp["profit"] = np.where(tmp["won"] == 1, tmp["stake"] * (tmp["odds"] - 1.0), -tmp["stake"])
                market_profit_df = tmp
                picks_for_policy.append(tmp)

        market_trade_summary = _summarize_policy_predictions(market_profit_df)
        summary = {
            **metrics,
            **market_trade_summary,
            "market_id": market_id,
            "family": str(g["family"].iloc[0]),
            "selection_key": str(g["selection_key"].iloc[0]),
            "line": g["line"].iloc[0],
            "n_windows": int(g["window_id"].nunique()),
            "window_brier_std": float(window_brier.std(ddof=0)) if len(window_brier) > 1 else 0.0,
            "best_variant": str(variant_counts.index[0]),
            "best_calibration_method": str(calibration_counts.index[0]),
            "profit_supported": bool(support_profit),
        }
        summary["objective_score"] = _objective_score(summary)
        summary["quality_status"] = "validated" if summary["sample_size_validation"] >= 250 and summary["n_windows"] >= 3 and summary["brier"] <= 0.26 and summary["calibration_error"] <= 0.10 else "training"
        summary["operational_status"] = "live_enabled" if summary["quality_status"] == "validated" and summary["family"] != "corners_ou" else "live_blocked"
        summary["live_enabled"] = summary["operational_status"] == "live_enabled"
        summary["notes"] = f"variant={summary['best_variant']} cal={summary['best_calibration_method']} objective={summary['objective_score']:.2f}"
        market_rows.append(summary)

    market_metrics_df = pd.DataFrame(market_rows).sort_values(["objective_score", "market_id"], ascending=[False, True]).reset_index(drop=True)

    policy_source_df = pd.concat(picks_for_policy, ignore_index=True) if picks_for_policy else pd.DataFrame()
    policy_rows = []
    best_policy: dict | None = None
    best_policy_score = -1e18
    best_policy_picks = pd.DataFrame()
    holdout_windows: list[int] = []

    if not policy_source_df.empty:
        enrich = market_metrics_df[["market_id", "roi", "positive_window_rate", "brier", "calibration_error", "objective_score", "profit_supported"]].rename(columns={"roi": "market_roi"})
        policy_source_df = policy_source_df.merge(enrich, on="market_id", how="left")
        policy_source_df["market_roi"] = policy_source_df["market_roi"].fillna(0.0)
        policy_source_df["positive_window_rate"] = policy_source_df["positive_window_rate"].fillna(0.0)
        policy_source_df["brier"] = policy_source_df["brier"].fillna(0.25)
        policy_source_df["calibration_error"] = policy_source_df["calibration_error"].fillna(0.10)

        train_policy_df, holdout_policy_df, holdout_windows = _split_policy_train_holdout(policy_source_df)

        total_policies = len(POLICY_GRID)
        for idx, policy in enumerate(POLICY_GRID, start=1):
            picked_train_base = _policy_pick_frame(train_policy_df, policy)
            picked_holdout_base = _policy_pick_frame(holdout_policy_df, policy)
            league_variants = _league_variant_candidates(picked_train_base)
            best_variant_row = None
            best_variant_score = -1e18
            for league_variant in league_variants:
                allowed_leagues = league_variant.get("allowed_leagues", [])
                picked_train = _apply_league_filter(picked_train_base, allowed_leagues)
                picked_holdout = _apply_league_filter(picked_holdout_base, allowed_leagues)
                picked = pd.concat([picked_train, picked_holdout], ignore_index=True)
                train_summary = _summarize_policy_predictions(picked_train)
                holdout_summary = _summarize_policy_predictions(picked_holdout)
                summary = _summarize_policy_predictions(picked)

                final_holdout_windows = holdout_windows[-2:] if len(holdout_windows) >= 2 else holdout_windows
                final_holdout_df = picked_holdout[picked_holdout["window_id"].isin(final_holdout_windows)].copy() if not picked_holdout.empty and final_holdout_windows else pd.DataFrame()
                final_holdout_summary = _summarize_policy_predictions(final_holdout_df)

                train_objective = (
                    train_summary["roi"] * 180.0
                    + train_summary["profit"] * 0.08
                    + train_summary["positive_window_rate"] * 10.0
                    + train_summary["window_coverage"] * 0.80
                    - abs(train_summary["max_drawdown"]) * 0.04
                )
                holdout_objective = (
                    holdout_summary["roi"] * 520.0
                    + holdout_summary["profit"] * 0.24
                    + holdout_summary["positive_window_rate"] * 24.0
                    + holdout_summary["window_coverage"] * 2.40
                    - abs(holdout_summary["max_drawdown"]) * 0.05
                )
                final_holdout_objective = (
                    final_holdout_summary["roi"] * 680.0
                    + final_holdout_summary["profit"] * 0.30
                    + final_holdout_summary["positive_window_rate"] * 30.0
                    - abs(final_holdout_summary["max_drawdown"]) * 0.06
                )
                objective = (train_objective * 0.20) + (holdout_objective * 0.45) + (final_holdout_objective * 0.35)
                if summary["picks"] == 0:
                    objective = -1e9
                if holdout_summary["picks"] == 0:
                    objective -= 180.0
                if holdout_summary["picks"] < 10:
                    objective -= 40.0
                if final_holdout_summary["picks"] == 0:
                    objective -= 220.0
                if final_holdout_summary["picks"] < 6:
                    objective -= 55.0
                if final_holdout_summary["roi"] < -0.05:
                    objective -= 180.0
                elif final_holdout_summary["roi"] < 0.0:
                    objective -= 60.0
                if summary["picks"] < 24:
                    objective -= 30.0
                elif summary["picks"] < 40:
                    objective -= 10.0
                if holdout_summary["profit"] > 0 and holdout_summary["roi"] > 0:
                    objective += 18.0
                if final_holdout_summary["profit"] > 0 and final_holdout_summary["roi"] > 0:
                    objective += 24.0
                if train_summary["profit"] > 0 and holdout_summary["profit"] > 0 and final_holdout_summary["profit"] > 0:
                    objective += 10.0
                tiebreak = _policy_tiebreak_score(policy, summary) + _league_filter_tiebreak(allowed_leagues)
                row = {
                    **policy,
                    **summary,
                    "league_filter_mode": str(league_variant.get("league_filter_mode", "all")),
                    "allowed_leagues": "|".join(str(x) for x in allowed_leagues) if allowed_leagues else "",
                    "train_picks": train_summary["picks"],
                    "train_profit": train_summary["profit"],
                    "train_roi": train_summary["roi"],
                    "holdout_picks": holdout_summary["picks"],
                    "holdout_profit": holdout_summary["profit"],
                    "holdout_roi": holdout_summary["roi"],
                    "holdout_positive_window_rate": holdout_summary["positive_window_rate"],
                    "final_holdout_windows": "|".join(str(x) for x in final_holdout_windows),
                    "final_holdout_picks": final_holdout_summary["picks"],
                    "final_holdout_profit": final_holdout_summary["profit"],
                    "final_holdout_roi": final_holdout_summary["roi"],
                    "objective_score": objective,
                    "tiebreak_score": tiebreak,
                }
                candidate_score = objective + (tiebreak * 1e-3)
                if candidate_score > best_variant_score:
                    best_variant_score = candidate_score
                    best_variant_row = row
                if summary["picks"] > 0 and holdout_summary["picks"] > 0 and final_holdout_summary["picks"] > 0 and candidate_score > best_policy_score:
                    best_policy_score = candidate_score
                    best_policy = dict(policy)
                    best_policy["league_filter_mode"] = str(league_variant.get("league_filter_mode", "all"))
                    best_policy["allowed_leagues"] = list(allowed_leagues)
                    best_policy_picks = picked.copy()
            if best_variant_row is not None:
                if progress is not None:
                    progress("policy_search", current=idx, total=total_policies, extra={"policy": best_variant_row["name"], "holdout_roi": f"{best_variant_row['holdout_roi']:.3f}", "final_roi": f"{best_variant_row['final_holdout_roi']:.3f}", "picks": best_variant_row['picks']})
                policy_rows.append(best_variant_row)

    policy_df = pd.DataFrame(policy_rows).sort_values(["objective_score", "holdout_roi", "roi", "profit", "picks", "tiebreak_score"], ascending=[False, False, False, False, False, False]).reset_index(drop=True) if policy_rows else pd.DataFrame()
    if best_policy is None and not policy_df.empty:
        nonzero_df = policy_df[policy_df["picks"] > 0].copy()
        if not nonzero_df.empty:
            chosen_name = str(nonzero_df.iloc[0]["name"])
            chosen_row = next((row for row in POLICY_GRID if row["name"] == chosen_name), None)
            if chosen_row is not None:
                best_policy = dict(chosen_row)
                best_policy_picks = _apply_league_filter(_policy_pick_frame(policy_source_df, best_policy), best_policy.get("allowed_leagues", []))
    if best_policy is None:
        best_policy = {"name": "fallback", "market_scope": "goals_ou_under_2_5", "min_edge": 0.00, "min_ev": 0.00, "min_model_prob": 0.42, "min_odds": 1.35, "max_odds": 2.80, "min_market_roi": -0.05, "max_picks_per_window": 8, "league_filter_mode": "all", "allowed_leagues": []}

    market_state_df = market_metrics_df.copy()
    market_state_df["policy_name"] = best_policy["name"]
    market_state_df["policy_min_edge"] = float(best_policy["min_edge"])
    market_state_df["policy_min_ev"] = float(best_policy["min_ev"])
    market_state_df["policy_min_model_prob"] = float(best_policy["min_model_prob"])
    market_state_df["policy_min_odds"] = float(best_policy.get("min_odds", 1.01))
    market_state_df["policy_max_odds"] = float(best_policy["max_odds"])
    market_state_df["policy_market_scope"] = str(best_policy.get("market_scope", "all"))
    market_state_df["policy_min_market_roi"] = float(best_policy.get("min_market_roi", -0.05))
    market_state_df["policy_max_picks_per_window"] = -1 if best_policy.get("max_picks_per_window") is None else int(best_policy.get("max_picks_per_window"))
    market_state_df["policy_league_filter_mode"] = str(best_policy.get("league_filter_mode", "all"))
    market_state_df["policy_allowed_leagues"] = "|".join(str(x) for x in best_policy.get("allowed_leagues", []))

    calibration_payload = {"method": "identity", "markets": {str(mid): {"kind": "identity", "method": "identity"} for mid in predictions_df["market_id"].unique().tolist()}}

    artifact_dir = Path(out_dir)
    artifact_dir.mkdir(parents=True, exist_ok=True)
    reports_dir = artifact_dir / "reports"
    reports_dir.mkdir(parents=True, exist_ok=True)
    validation_dir = artifact_dir / "validation"
    validation_dir.mkdir(parents=True, exist_ok=True)

    predictions_path = validation_dir / "autotune_predictions.csv"
    market_metrics_path = validation_dir / "market_metrics.csv"
    policy_path = validation_dir / "policy_leaderboard.csv"
    compact_policy_path = validation_dir / "policy_unique_leaderboard.csv"
    best_policy_path = validation_dir / "best_policy.json"
    report_path = reports_dir / "autotune_report.md"
    diagnostics_report_path = reports_dir / "policy_diagnostics.md"
    diagnostics_json_path = validation_dir / "policy_diagnostics.json"
    best_picks_path = validation_dir / "best_policy_picks.csv"
    market_breakdown_path = validation_dir / "best_policy_breakdown_by_market.csv"
    odds_breakdown_path = validation_dir / "best_policy_breakdown_by_odds.csv"
    league_breakdown_path = validation_dir / "best_policy_breakdown_by_league.csv"

    compact_policy_df = _compact_policy_leaderboard(policy_df)
    diagnostics, breakdown_market_df, breakdown_odds_df, breakdown_league_df = _diagnose_policy_behavior(policy_source_df, best_policy, best_policy_picks, policy_df, holdout_windows=holdout_windows)

    predictions_df.to_csv(predictions_path, index=False)
    market_metrics_df.to_csv(market_metrics_path, index=False)
    policy_df.to_csv(policy_path, index=False)
    compact_policy_df.to_csv(compact_policy_path, index=False)
    best_policy_picks.to_csv(best_picks_path, index=False)
    breakdown_market_df.to_csv(market_breakdown_path, index=False)
    breakdown_odds_df.to_csv(odds_breakdown_path, index=False)
    breakdown_league_df.to_csv(league_breakdown_path, index=False)
    diagnostics_json_path.write_text(json.dumps(diagnostics, ensure_ascii=False, indent=2), encoding="utf-8")
    best_policy_path.write_text(json.dumps(best_policy, ensure_ascii=False, indent=2), encoding="utf-8")

    lines = [
        "# BetBotPro quantitative autotune report",
        "",
        f"- ventanas walk-forward: {predictions_df['window_id'].nunique()}",
        f"- mercados evaluados: {market_metrics_df['market_id'].nunique()}",
        f"- policy ganadora: {best_policy['name']}",
        f"- market_scope: {best_policy.get('market_scope', 'all')}",
        f"- min_edge: {best_policy['min_edge']:.4f}",
        f"- min_ev: {best_policy['min_ev']:.4f}",
        f"- min_model_prob: {best_policy['min_model_prob']:.4f}",
        f"- min_odds: {best_policy.get('min_odds', 1.01):.2f}",
        f"- max_odds: {best_policy['max_odds']:.2f}",
        f"- holdout_windows: {holdout_windows}",
        f"- min_market_roi: {best_policy.get('min_market_roi', -0.05):.2f}",
        f"- max_picks_per_window: {best_policy.get('max_picks_per_window', 'all')}",
        f"- league_filter_mode: {best_policy.get('league_filter_mode', 'all')}",
        f"- allowed_leagues: {best_policy.get('allowed_leagues', [])}",
        "",
        "## Top markets",
        "",
        _df_to_table(market_metrics_df.head(12)),
    ]
    if not compact_policy_df.empty:
        lines.extend(["", "## Policy leaderboard (unique outcomes)", "", _df_to_table(compact_policy_df.head(50))])
    report_path.write_text("\n".join(lines), encoding="utf-8")

    diag_lines = [
        "# BetBotPro policy diagnostics",
        "",
        "## Policy ganadora",
        "",
        json.dumps(best_policy, ensure_ascii=False, indent=2),
        "",
        "## Resumen policy ganadora",
        "",
        json.dumps(diagnostics.get("best_policy_summary", {}), ensure_ascii=False, indent=2),
        "",
        "## Embudo de filtros",
        "",
        _df_to_table(pd.DataFrame(diagnostics.get("filter_path", []))),
        "",
        "## Policies únicas top",
        "",
        _df_to_table(compact_policy_df.head(20)),
        "",
        "## Breakdown por mercado",
        "",
        _df_to_table(breakdown_market_df.head(20)),
        "",
        "## Breakdown por tramo de cuota",
        "",
        _df_to_table(breakdown_odds_df),
        "",
        "## Breakdown por liga",
        "",
        _df_to_table(breakdown_league_df.head(30)),
    ]
    diagnostics_report_path.write_text("\n".join(diag_lines), encoding="utf-8")

    return {
        "predictions_df": predictions_df,
        "market_metrics_df": market_metrics_df,
        "market_state_df": market_state_df,
        "policy_df": policy_df,
        "policy_unique_df": compact_policy_df,
        "best_policy": best_policy,
        "best_policy_picks": best_policy_picks,
        "calibration_payload": calibration_payload,
        "predictions_csv": str(predictions_path),
        "market_metrics_csv": str(market_metrics_path),
        "policy_leaderboard_csv": str(policy_path),
        "policy_unique_leaderboard_csv": str(compact_policy_path),
        "best_policy_json": str(best_policy_path),
        "autotune_report_md": str(report_path),
        "policy_diagnostics_json": str(diagnostics_json_path),
        "policy_diagnostics_md": str(diagnostics_report_path),
        "best_policy_picks_csv": str(best_picks_path),
        "best_policy_breakdown_by_market_csv": str(market_breakdown_path),
        "best_policy_breakdown_by_odds_csv": str(odds_breakdown_path),
        "best_policy_breakdown_by_league_csv": str(league_breakdown_path),
    }
