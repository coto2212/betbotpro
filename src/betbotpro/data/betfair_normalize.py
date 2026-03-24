from __future__ import annotations

from pathlib import Path
import re
import unicodedata

import pandas as pd

from betbotpro.config import SETTINGS
from betbotpro.data.competition_mapper import canonical_competition_name
from betbotpro.models.calibrators import calibrate_market_probability, load_calibrators
from betbotpro.models.goals_poisson import load_goals_poisson_model, predict_market_probability
from betbotpro.models.match_odds_model import load_match_odds_model, predict_match_odds_probabilities


def _norm_name(text: str) -> str:
    text = str(text or "").strip().lower()
    text = unicodedata.normalize("NFKD", text)
    text = "".join(ch for ch in text if not unicodedata.combining(ch))
    text = re.sub(r"[^a-z0-9]+", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def _split_event_name(event_name: str) -> tuple[str, str]:
    if not event_name:
        return "Home", "Away"
    for sep in [" v ", " vs ", " @ "]:
        if sep in event_name:
            parts = event_name.split(sep, 1)
            return parts[0].strip(), parts[1].strip()
    return event_name.strip(), "Away"


def _runner_name_map(runners_json) -> dict:
    out = {}
    for r in runners_json or []:
        out[(r.get("selectionId"), r.get("handicap", 0.0))] = r.get("runnerName")
    return out


def _line_from_market_type(betfair_market_type: str):
    mapping = {"OVER_UNDER_15": 1.5, "OVER_UNDER_25": 2.5, "OVER_UNDER_35": 3.5, "OVER_UNDER_45": 4.5}
    return mapping.get(str(betfair_market_type))


def _market_id_from_row(betfair_market_type: str, runner_name: str, home_team: str, away_team: str) -> tuple[str | None, str | None, float | None, str | None]:
    mt = str(betfair_market_type)
    rn = str(runner_name or "").strip()
    if mt in {"OVER_UNDER_15", "OVER_UNDER_25", "OVER_UNDER_35", "OVER_UNDER_45"}:
        line = _line_from_market_type(mt)
        low = rn.lower()
        if low.startswith("over"):
            return f"goals_ou_over_{str(line).replace('.', '_')}", "goals_ou", line, "over"
        if low.startswith("under"):
            return f"goals_ou_under_{str(line).replace('.', '_')}", "goals_ou", line, "under"
    if mt == "MATCH_ODDS":
        if rn.lower() == "the draw":
            return "match_odds_draw", "match_odds", None, "draw"
        if _norm_name(rn) == _norm_name(home_team):
            return "match_odds_home", "match_odds", None, "home"
        if _norm_name(rn) == _norm_name(away_team):
            return "match_odds_away", "match_odds", None, "away"
    if mt == "DRAW_NO_BET":
        if _norm_name(rn) == _norm_name(home_team):
            return "draw_no_bet_home", "draw_no_bet", None, "home"
        if _norm_name(rn) == _norm_name(away_team):
            return "draw_no_bet_away", "draw_no_bet", None, "away"
    if mt == "BOTH_TEAMS_TO_SCORE" and rn.lower() == "yes":
        return "btts_yes", "btts", None, "yes"
    return None, None, None, None


def _build_team_lookup(model: dict) -> set[tuple[str, str]]:
    out: set[tuple[str, str]] = set()
    for row in model.get("team_table", []):
        league = str(row.get("league", "")).strip()
        team_norm = str(row.get("team_norm", "")).strip()
        if league and team_norm:
            out.add((league, team_norm))
    return out


def _predict_model_probability(market_id: str, league: str, home_team: str, away_team: str, goals_model: dict, match_odds_model: dict | None) -> float:
    if market_id.startswith("match_odds_") or market_id.startswith("draw_no_bet_"):
        if match_odds_model is not None:
            probs = predict_match_odds_probabilities(match_odds_model, goals_model, league, home_team, away_team)
            if market_id in probs:
                return float(probs[market_id])
    return float(predict_market_probability(goals_model, league, home_team, away_team, market_id))


def build_live_snapshots(
    catalogue_df: pd.DataFrame,
    books_df: pd.DataFrame,
    model_path: str | Path | None = None,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    if catalogue_df is None or catalogue_df.empty:
        return (
            pd.DataFrame(columns=["betfair_market_type"]),
            pd.DataFrame(columns=[
                "fixture_id", "league", "raw_league", "canonical_league", "league_supported",
                "home_team", "away_team", "kickoff_utc", "market_id", "family", "selection_key",
                "line", "odds", "model_prob", "betfair_market_id", "selection_id", "betfair_market_type",
                "model_coverage_ok",
            ]),
        )

    if model_path is None:
        model_path = Path("artifacts") / "models" / "goals_poisson.json"

    goals_model = None
    match_odds_model = None
    calibrators = None
    team_lookup: set[tuple[str, str]] = set()

    try:
        goals_model = load_goals_poisson_model(model_path)
        team_lookup = _build_team_lookup(goals_model)
    except Exception:
        goals_model = None

    try:
        match_odds_model = load_match_odds_model(Path(model_path).with_name("match_odds_model.json"))
    except Exception:
        match_odds_model = None

    try:
        calibrators = load_calibrators(Path(model_path).parents[1] / "calibration" / "calibrators.json")
    except Exception:
        calibrators = None

    allowed_leagues = set(SETTINGS.active_leagues or SETTINGS.leagues)

    if books_df is None or books_df.empty:
        return (
            catalogue_df[["betfair_market_type"]].dropna().drop_duplicates().reset_index(drop=True),
            pd.DataFrame(),
        )

    rows = []
    catalogue_rows = []

    for _, market_row in catalogue_df.iterrows():
        raw_league = str(market_row.get("competition_name", "") or "")
        canonical_league = canonical_competition_name(raw_league)
        league_supported = canonical_league in allowed_leagues if canonical_league else False

        event_name = str(market_row.get("event_name", ""))
        home_team, away_team = _split_event_name(event_name)
        runner_names = _runner_name_map(market_row.get("runners_json"))

        model_coverage_ok = True
        if goals_model is not None and canonical_league:
            home_key = (canonical_league, _norm_name(home_team))
            away_key = (canonical_league, _norm_name(away_team))
            model_coverage_ok = home_key in team_lookup and away_key in team_lookup
        elif goals_model is not None and canonical_league is None:
            model_coverage_ok = False

        market_books = books_df[books_df["betfair_market_id"] == market_row["betfair_market_id"]].copy()
        market_kept = False

        for _, b in market_books.iterrows():
            runner_name = runner_names.get((b["selection_id"], b.get("handicap", 0.0)))
            market_id, family, line, selection_key = _market_id_from_row(market_row["betfair_market_type"], runner_name, home_team, away_team)
            if not market_id:
                continue

            odds = b.get("best_back_price")
            if odds is None:
                continue
            odds = float(odds)

            if goals_model is not None and canonical_league:
                try:
                    model_prob = _predict_model_probability(market_id, canonical_league, home_team, away_team, goals_model, match_odds_model)
                except Exception:
                    model_prob = max(min(1.0 / odds, 0.98), 0.02)
                    model_coverage_ok = False
            else:
                model_prob = max(min(1.0 / odds, 0.98), 0.02)

            model_prob = calibrate_market_probability(model_prob, market_id, calibrators)

            rows.append({
                "fixture_id": market_row.get("event_id"),
                "league": canonical_league or raw_league,
                "raw_league": raw_league,
                "canonical_league": canonical_league,
                "league_supported": league_supported,
                "home_team": home_team,
                "away_team": away_team,
                "kickoff_utc": market_row.get("market_start_time"),
                "market_id": market_id,
                "family": family,
                "selection_key": selection_key,
                "line": line,
                "odds": odds,
                "model_prob": model_prob,
                "betfair_market_id": market_row.get("betfair_market_id"),
                "selection_id": b.get("selection_id"),
                "betfair_market_type": market_row.get("betfair_market_type"),
                "model_coverage_ok": model_coverage_ok,
            })
            market_kept = True

        if market_kept:
            catalogue_rows.append({
                "betfair_market_type": market_row.get("betfair_market_type"),
                "competition_name": raw_league,
                "canonical_league": canonical_league,
                "league_supported": league_supported,
            })

    catalogue_snapshot = pd.DataFrame(catalogue_rows)
    if not catalogue_snapshot.empty:
        catalogue_snapshot = catalogue_snapshot.drop_duplicates().reset_index(drop=True)
    else:
        catalogue_snapshot = pd.DataFrame(columns=["betfair_market_type", "competition_name", "canonical_league", "league_supported"])

    fixture_odds_snapshot = pd.DataFrame(rows)
    return catalogue_snapshot, fixture_odds_snapshot
