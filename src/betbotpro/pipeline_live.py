from __future__ import annotations

from pathlib import Path

import pandas as pd
from pandas.errors import EmptyDataError

from betbotpro.data.betfair_auth import login_betfair
from betbotpro.data.betfair_catalogue import fetch_market_books, fetch_market_catalogue
from betbotpro.data.betfair_normalize import build_live_snapshots
from betbotpro.live.filters import apply_live_market_filters
from betbotpro.live.scorer import score_live_candidates
from betbotpro.markets.availability import availability_from_betfair_catalogue
from betbotpro.strategy.risk import apply_flat_risk
from betbotpro.strategy.selector import select_top_candidates
from betbotpro.utils.notify import send_pick_notifications, telegram_enabled


def _load_market_state(out_dir: Path) -> pd.DataFrame:
    path = out_dir / "market_state" / "market_state.csv"
    if not path.exists():
        raise FileNotFoundError(f"No existe market_state.csv: {path}")
    return pd.read_csv(path)


def _load_catalogue_snapshot(snapshot_path: Path) -> pd.DataFrame:
    if not snapshot_path.exists():
        return pd.DataFrame(columns=["betfair_market_type"])
    try:
        return pd.read_csv(snapshot_path)
    except EmptyDataError:
        return pd.DataFrame(columns=["betfair_market_type"])


def _load_fixture_odds_snapshot(snapshot_path: Path) -> pd.DataFrame:
    cols = [
        "fixture_id",
        "league",
        "raw_league",
        "canonical_league",
        "league_supported",
        "home_team",
        "away_team",
        "kickoff_utc",
        "market_id",
        "family",
        "selection_key",
        "line",
        "odds",
        "model_prob",
        "betfair_market_id",
        "selection_id",
        "betfair_market_type",
        "model_coverage_ok",
    ]
    if not snapshot_path.exists():
        return pd.DataFrame(columns=cols)
    try:
        return pd.read_csv(snapshot_path)
    except EmptyDataError:
        return pd.DataFrame(columns=cols)


def _resolve_artifacts_dir(out_dir: Path) -> Path:
    out_dir = Path(out_dir)

    market_state_path = out_dir / "market_state" / "market_state.csv"
    model_path = out_dir / "models" / "goals_poisson.json"

    if market_state_path.exists() or model_path.exists():
        return out_dir

    return Path("artifacts")


def fetch_betfair_snapshots(
    live_dir: Path,
    hours_ahead: int = 168,
    model_path: Path | None = None,
) -> dict:
    live_dir = Path(live_dir)
    live_dir.mkdir(parents=True, exist_ok=True)

    session = login_betfair()
    catalogue_df = fetch_market_catalogue(
        session,
        hours_ahead=hours_ahead,
        max_results=1000,
        use_market_type_filter=True,
    )

    market_ids = (
        catalogue_df["betfair_market_id"].dropna().astype(str).tolist()
        if not catalogue_df.empty
        else []
    )
    books_df = fetch_market_books(session, market_ids)

    if model_path is None:
        model_path = Path("artifacts") / "models" / "goals_poisson.json"

    catalogue_snapshot_df, fixture_odds_df = build_live_snapshots(
        catalogue_df,
        books_df,
        model_path=model_path,
    )

    catalogue_snapshot_path = live_dir / "catalogue_snapshot.csv"
    fixture_odds_path = live_dir / "fixture_odds_snapshot.csv"

    catalogue_snapshot_df.to_csv(catalogue_snapshot_path, index=False)
    fixture_odds_df.to_csv(fixture_odds_path, index=False)

    return {
        "catalogue_snapshot_path": str(catalogue_snapshot_path),
        "fixture_odds_path": str(fixture_odds_path),
        "catalogue_rows": len(catalogue_snapshot_df),
        "fixture_odds_rows": len(fixture_odds_df),
    }


def fetch_live_snapshot(out_dir: Path, hours_ahead: int = 168) -> dict:
    artifacts_dir = _resolve_artifacts_dir(out_dir)
    live_dir = Path("data") / "live"
    live_dir.mkdir(parents=True, exist_ok=True)

    model_path = artifacts_dir / "models" / "goals_poisson.json"

    return fetch_betfair_snapshots(
        live_dir=live_dir,
        hours_ahead=hours_ahead,
        model_path=model_path,
    )


def run_live(
    out_dir: Path,
    snapshot_path: Path | None = None,
    fixture_odds_path: Path | None = None,
    send_telegram: bool = True,
    auto_fetch_betfair: bool = False,
    hours_ahead: int = 168,
) -> dict:
    out_dir = _resolve_artifacts_dir(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    live_dir = Path("data") / "live"
    live_dir.mkdir(parents=True, exist_ok=True)

    if auto_fetch_betfair:
        fetch_betfair_snapshots(
            live_dir=live_dir,
            hours_ahead=hours_ahead,
            model_path=out_dir / "models" / "goals_poisson.json",
        )

    market_state_df = _load_market_state(out_dir)

    if snapshot_path is None:
        snapshot_path = live_dir / "catalogue_snapshot.csv"

    if fixture_odds_path is None:
        fixture_odds_path = live_dir / "fixture_odds_snapshot.csv"

    catalogue_df = _load_catalogue_snapshot(snapshot_path)
    availability_df = availability_from_betfair_catalogue(catalogue_df)
    live_df = apply_live_market_filters(market_state_df, availability_df)

    fixture_odds_df = _load_fixture_odds_snapshot(fixture_odds_path)
    candidates_df = score_live_candidates(live_df, fixture_odds_df)

    picks_df = select_top_candidates(
        candidates_df,
        min_edge=0.01,
        min_ev=0.01,
        max_picks=3,
        max_per_family=2,
        max_per_fixture=1,
    )

    picks_df = apply_flat_risk(picks_df, bankroll=250.0, max_stake_pct=0.01)

    telegram_results = []
    if send_telegram and telegram_enabled() and not picks_df.empty:
        telegram_results = send_pick_notifications(picks_df)

    availability_csv = live_dir / "availability_snapshot.csv"
    live_view_csv = live_dir / "live_market_view.csv"
    candidates_csv = live_dir / "candidates.csv"
    picks_csv = live_dir / "picks.csv"

    availability_df.to_csv(availability_csv, index=False)
    live_df.to_csv(live_view_csv, index=False)
    candidates_df.to_csv(candidates_csv, index=False)
    picks_df.to_csv(picks_csv, index=False)

    return {
        "market_state_rows": len(market_state_df),
        "catalogue_rows": len(catalogue_df),
        "availability_rows": len(availability_df),
        "live_view_rows": len(live_df),
        "fixture_odds_rows": len(fixture_odds_df),
        "candidate_rows": len(candidates_df),
        "pick_rows": len(picks_df),
        "telegram_sent": len(telegram_results),
        "availability_csv": str(availability_csv),
        "live_view_csv": str(live_view_csv),
        "candidates_csv": str(candidates_csv),
        "picks_csv": str(picks_csv),
        "live_allowed_now": int(live_df["live_allowed_now"].fillna(False).sum()) if not live_df.empty else 0,
    }


def score_live(out_dir: Path) -> dict:
    return run_live(
        out_dir=_resolve_artifacts_dir(out_dir),
        send_telegram=True,
        auto_fetch_betfair=False,
    )