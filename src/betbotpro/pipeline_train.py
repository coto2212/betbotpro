from __future__ import annotations

import json
from pathlib import Path

import pandas as pd


def _df_to_table(df: pd.DataFrame) -> str:
    try:
        return df.to_markdown(index=False)
    except Exception:
        if df.empty:
            return "(sin datos)"
        return df.to_csv(index=False)

from betbotpro.autotune import run_autotune
from betbotpro.markets.registry import build_market_registry
from betbotpro.models.corners_ml import fit_corners_model, save_corners_model
from betbotpro.models.goals_poisson import fit_goals_poisson_model, save_goals_poisson_model
from betbotpro.models.match_odds_model import fit_match_odds_model, save_match_odds_model
from betbotpro.models.model_store import build_manifest, save_manifest
from betbotpro.validation.market_state_builder import build_market_state
from betbotpro.utils.progress import TrainProgressReporter


def _write_validation_report(path: Path, validation_df: pd.DataFrame, market_state_df: pd.DataFrame, policy_df: pd.DataFrame | None = None) -> None:
    validated = int((validation_df["quality_status"] == "validated").sum()) if not validation_df.empty else 0
    live_enabled = int(market_state_df["live_enabled"].fillna(False).sum()) if not market_state_df.empty else 0
    lines = [
        "# BetBotPro v4.6 quantitative validation report",
        "",
        f"- markets evaluados: {len(validation_df)}",
        f"- markets validated: {validated}",
        f"- markets live_enabled: {live_enabled}",
        "",
    ]
    if not validation_df.empty:
        top = validation_df.sort_values(["objective_score", "brier"], ascending=[False, True]).head(12)
        lines.append("## Top markets")
        lines.append("")
        lines.append(_df_to_table(top))
    if policy_df is not None and not policy_df.empty:
        lines.append("")
        lines.append("## Policy leaderboard")
        lines.append("")
        lines.append(_df_to_table(policy_df))
    path.write_text("\n".join(lines), encoding="utf-8")


def run_train(historical: Path, out_dir: Path) -> dict:
    out_dir.mkdir(parents=True, exist_ok=True)
    validation_dir = out_dir / "validation"
    market_state_dir = out_dir / "market_state"
    models_dir = out_dir / "models"
    calibration_dir = out_dir / "calibration"

    for d in [validation_dir, market_state_dir, models_dir, calibration_dir]:
        d.mkdir(parents=True, exist_ok=True)

    progress_log = out_dir / "logs" / "train.log"
    reporter = TrainProgressReporter(log_path=progress_log)

    reporter.phase(1, "Cargando histórico", detail=str(historical))
    if not historical.exists():
        raise FileNotFoundError(f"No existe historical.csv: {historical}")

    historical_df = pd.read_csv(historical)
    if historical_df.empty:
        raise ValueError(f"historical.csv está vacío: {historical}")

    reporter.phase(2, "Construyendo registry")
    registry = pd.DataFrame(build_market_registry())
    registry.to_csv(validation_dir / "registry_snapshot.csv", index=False)

    reporter.phase(3, "Autotune walk-forward", detail=f"rows={len(historical_df)}")
    autotune = run_autotune(historical_df, out_dir, progress=reporter.update)
    validation_df = autotune["market_metrics_df"]
    market_state_df = build_market_state(autotune["market_state_df"])
    policy_df = autotune["policy_df"]

    validation_df.to_csv(validation_dir / "market_metrics.csv", index=False)
    validation_df.to_json(validation_dir / "market_metrics.json", orient="records", force_ascii=False, indent=2)

    market_state_df.to_csv(market_state_dir / "market_state.csv", index=False)
    market_state_dir.joinpath("market_state.json").write_text(
        market_state_df.to_json(orient="records", force_ascii=False, indent=2),
        encoding="utf-8",
    )

    best_policy = autotune["best_policy"]
    (market_state_dir / "best_policy.json").write_text(json.dumps(best_policy, ensure_ascii=False, indent=2), encoding="utf-8")

    reporter.phase(4, "Entrenando modelos finales")
    goals_model = fit_goals_poisson_model(historical_df)
    goals_model_path = models_dir / "goals_poisson.json"
    save_goals_poisson_model(goals_model, goals_model_path)

    match_odds_model = fit_match_odds_model(historical_df, goals_model)
    match_odds_model_path = models_dir / "match_odds_model.json"
    save_match_odds_model(match_odds_model, match_odds_model_path)

    corners_model = fit_corners_model(historical_df)
    corners_model_path = models_dir / "corners_model.json"
    save_corners_model(corners_model, corners_model_path)

    calibrators = {"method": "identity", "markets": {str(mid): {"kind": "identity", "method": "identity"} for mid in validation_df["market_id"].tolist()}}
    calibrators_path = calibration_dir / "calibrators.json"
    calibrators_path.write_text(json.dumps(calibrators, ensure_ascii=False, indent=2), encoding="utf-8")

    reporter.phase(5, "Escribiendo artefactos")
    validation_report_path = validation_dir / "validation_report.md"
    _write_validation_report(validation_report_path, validation_df, market_state_df, policy_df)

    model_manifest_path = models_dir / "manifest.json"
    save_manifest(
        build_manifest(
            goals_poisson=str(goals_model_path.name),
            match_odds=str(match_odds_model_path.name),
            corners=str(corners_model_path.name),
        ),
        model_manifest_path,
    )
    calibration_manifest_path = calibration_dir / "manifest.json"
    save_manifest(build_manifest(calibrators=str(calibrators_path.name)), calibration_manifest_path)

    reporter.phase(6, "Finalizando")
    reporter.done(detail=f"validation_rows={len(validation_df)} | best_policy={best_policy.get('name', 'n/a')}")

    return {
        "historical": str(historical),
        "historical_rows": len(historical_df),
        "registry_rows": len(registry),
        "validation_rows": len(validation_df),
        "market_state_rows": len(market_state_df),
        "market_metrics_csv": str(validation_dir / "market_metrics.csv"),
        "market_metrics_json": str(validation_dir / "market_metrics.json"),
        "market_state_csv": str(market_state_dir / "market_state.csv"),
        "market_state_json": str(market_state_dir / "market_state.json"),
        "goals_model_json": str(goals_model_path),
        "match_odds_model_json": str(match_odds_model_path),
        "corners_model_json": str(corners_model_path),
        "calibrators_json": str(calibrators_path),
        "validation_report_md": str(validation_report_path),
        "model_manifest_json": str(model_manifest_path),
        "calibration_manifest_json": str(calibration_manifest_path),
        "policy_leaderboard_csv": autotune["policy_leaderboard_csv"],
        "best_policy_json": autotune["best_policy_json"],
        "autotune_predictions_csv": autotune["predictions_csv"],
        "autotune_report_md": autotune["autotune_report_md"],
        "best_policy_picks_csv": autotune["best_policy_picks_csv"],
        "policy_unique_leaderboard_csv": autotune["policy_unique_leaderboard_csv"],
        "policy_diagnostics_json": autotune["policy_diagnostics_json"],
        "policy_diagnostics_md": autotune["policy_diagnostics_md"],
        "best_policy_breakdown_by_market_csv": autotune["best_policy_breakdown_by_market_csv"],
        "best_policy_breakdown_by_odds_csv": autotune["best_policy_breakdown_by_odds_csv"],
        "best_policy_breakdown_by_league_csv": autotune["best_policy_breakdown_by_league_csv"],
        "train_log": str(progress_log),
    }
