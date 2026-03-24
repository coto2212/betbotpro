from __future__ import annotations

from pathlib import Path

import pandas as pd


def _df_to_table(df: pd.DataFrame) -> str:
    try:
        return df.to_markdown(index=False)
    except Exception:
        if df.empty:
            return "(sin datos)"
        return df.to_csv(index=False)

from betbotpro.models.calibrators import fit_market_calibrators, calibrate_market_probability
from betbotpro.models.goals_poisson import fit_goals_poisson_model, predict_market_probability
from betbotpro.strategy.risk import cap_stake
from betbotpro.validation.walkforward import build_walkforward_windows, split_window


def _pick_odds_col(df: pd.DataFrame, candidates: list[str]) -> str | None:
    for c in candidates:
        if c in df.columns:
            return c
    return None


def _simulate_window(train_df: pd.DataFrame, valid_df: pd.DataFrame) -> pd.DataFrame:
    if train_df.empty or valid_df.empty:
        return pd.DataFrame()

    goals_model = fit_goals_poisson_model(train_df)
    calibrators = fit_market_calibrators(train_df, method="sigmoid")

    over_col = _pick_odds_col(valid_df, ["Avg>2.5", "B365>2.5", "P>2.5"])
    under_col = _pick_odds_col(valid_df, ["Avg<2.5", "B365<2.5", "P<2.5"])
    if over_col is None or under_col is None:
        return pd.DataFrame()

    rows = []
    for _, row in valid_df.iterrows():
        for market_id, odds_col, outcome in [
            ("goals_ou_over_2_5", over_col, 1 if float(row["goals_home"]) + float(row["goals_away"]) > 2.5 else 0),
            ("goals_ou_under_2_5", under_col, 1 if float(row["goals_home"]) + float(row["goals_away"]) < 2.5 else 0),
        ]:
            odds = pd.to_numeric(row.get(odds_col), errors="coerce")
            if pd.isna(odds) or float(odds) <= 1.01:
                continue
            base_prob = predict_market_probability(goals_model, str(row["league"]), str(row["home"]), str(row["away"]), market_id)
            model_prob = calibrate_market_probability(base_prob, market_id, calibrators)
            implied_prob = 1.0 / float(odds)
            edge = model_prob - implied_prob
            ev = (model_prob * float(odds)) - 1.0
            if edge < 0.01 or ev < 0.01:
                continue
            stake = cap_stake(250.0, 0.01)
            profit = stake * (float(odds) - 1.0) if outcome == 1 else -stake
            rows.append({
                "date": row["date"],
                "league": row["league"],
                "home": row["home"],
                "away": row["away"],
                "market_id": market_id,
                "odds": float(odds),
                "model_prob": float(model_prob),
                "implied_prob": float(implied_prob),
                "edge": float(edge),
                "ev": float(ev),
                "won": int(outcome),
                "stake": float(stake),
                "profit": float(profit),
            })
    return pd.DataFrame(rows)


def _summarize_picks(picks_df: pd.DataFrame) -> pd.DataFrame:
    if picks_df.empty:
        return pd.DataFrame(columns=["market_id", "picks", "wins", "hit_rate", "profit", "roi"])
    g = picks_df.groupby("market_id").agg(
        picks=("market_id", "size"),
        wins=("won", "sum"),
        profit=("profit", "sum"),
        stake=("stake", "sum"),
    ).reset_index()
    g["hit_rate"] = g["wins"] / g["picks"]
    g["roi"] = g["profit"] / g["stake"]
    return g.sort_values("roi", ascending=False).reset_index(drop=True)


def _write_backtest_report(path: Path, summary_df: pd.DataFrame, picks_df: pd.DataFrame, windows: int) -> None:
    total_profit = float(picks_df["profit"].sum()) if not picks_df.empty else 0.0
    total_stake = float(picks_df["stake"].sum()) if not picks_df.empty else 0.0
    roi = (total_profit / total_stake) if total_stake > 0 else 0.0
    hit_rate = float(picks_df["won"].mean()) if not picks_df.empty else 0.0

    lines = [
        "# Backtest report v4.1",
        "",
        f"- ventanas walk-forward: {windows}",
        f"- picks simulados: {len(picks_df)}",
        f"- stake total: {total_stake:.2f}",
        f"- profit total: {total_profit:.2f}",
        f"- ROI total: {roi:.4f}",
        f"- hit rate: {hit_rate:.4f}",
        "",
    ]
    if not summary_df.empty:
        lines.append("## Resumen por mercado")
        lines.append("")
        lines.append(_df_to_table(summary_df))
    path.write_text("\n".join(lines), encoding="utf-8")


def run_backtest(historical: Path, out_dir: Path) -> dict:
    out_dir.mkdir(parents=True, exist_ok=True)
    validation_dir = out_dir / "validation"
    reports_dir = out_dir / "reports"
    validation_dir.mkdir(parents=True, exist_ok=True)
    reports_dir.mkdir(parents=True, exist_ok=True)

    if not historical.exists():
        raise FileNotFoundError(f"No existe historical.csv: {historical}")

    historical_df = pd.read_csv(historical)
    if historical_df.empty:
        raise ValueError(f"historical.csv está vacío: {historical}")

    windows = build_walkforward_windows(historical_df)
    simulated_parts = []
    for window in windows:
        train_df, valid_df = split_window(historical_df, window)
        part = _simulate_window(train_df, valid_df)
        if not part.empty:
            simulated_parts.append(part)

    picks_df = pd.concat(simulated_parts, ignore_index=True) if simulated_parts else pd.DataFrame()
    summary_df = _summarize_picks(picks_df)

    picks_csv = validation_dir / "simulated_picks.csv"
    metrics_csv = validation_dir / "backtest_market_metrics.csv"
    report_md = reports_dir / "backtest_report.md"

    picks_df.to_csv(picks_csv, index=False)
    summary_df.to_csv(metrics_csv, index=False)
    _write_backtest_report(report_md, summary_df, picks_df, len(windows))

    total_profit = float(picks_df["profit"].sum()) if not picks_df.empty else 0.0
    total_stake = float(picks_df["stake"].sum()) if not picks_df.empty else 0.0
    roi = (total_profit / total_stake) if total_stake > 0 else 0.0

    return {
        "historical": str(historical),
        "walkforward_windows": len(windows),
        "simulated_picks": int(len(picks_df)),
        "total_profit": total_profit,
        "total_stake": total_stake,
        "roi": roi,
        "simulated_picks_csv": str(picks_csv),
        "backtest_market_metrics_csv": str(metrics_csv),
        "backtest_report_md": str(report_md),
    }
