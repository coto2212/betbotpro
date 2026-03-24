from __future__ import annotations

from pathlib import Path

import pandas as pd
import typer
from rich import print

from betbotpro.config import SETTINGS
from betbotpro.markets.registry import build_market_registry
from betbotpro.pipeline import BetBotProV4
from betbotpro.strategy.market_state import load_market_state
from betbotpro.utils.logging import setup_logging

app = typer.Typer(add_completion=False)


@app.command("doctor")
def doctor() -> None:
    setup_logging()
    registry = build_market_registry()
    print({
        "project": SETTINGS.project_name,
        "active_leagues": SETTINGS.active_leagues,
        "goals_lines": SETTINGS.model.goals_lines,
        "corners_lines": SETTINGS.model.corners_lines,
        "registry_rows": len(registry),
        "data_dir": SETTINGS.data_dir,
        "artifacts_dir": SETTINGS.artifacts_dir,
        "telegram_configured": bool(SETTINGS.telegram_bot_token and SETTINGS.telegram_chat_id),
        "betfair_configured": bool(SETTINGS.betfair_app_key and SETTINGS.betfair_username and SETTINGS.betfair_password),
    })


@app.command("market-status")
def market_status(file: Path = Path("artifacts/market_state/market_state.csv")) -> None:
    setup_logging()
    if not file.exists():
        print(f"No existe todavía: {file}")
        return
    df = pd.read_csv(file)
    if df.empty:
        print("market_state vacío")
        return
    cols = [c for c in ["market_id", "family", "selection_key", "line", "quality_status", "operational_status", "live_enabled", "sample_size_validation", "notes"] if c in df.columns]
    print(df[cols].to_string(index=False))


@app.command("build-historical")
def build_historical() -> None:
    setup_logging()
    print("Usa data/historical.csv legado como base inicial. TODO: reconectar descarga football-data si quieres regenerarlo.")


@app.command()
def train(
    historical: Path = Path("data/historical.csv"),
    out_dir: Path = Path("artifacts"),
) -> None:
    setup_logging()
    bot = BetBotProV4()
    print(f"Iniciando train cuantitativo sobre {historical} -> {out_dir}")
    result = bot.train(historical, out_dir)
    print(result)
    if isinstance(result, dict) and result.get("train_log"):
        print(f"Log: {result['train_log']}")


@app.command()
def backtest(
    historical: Path = Path("data/historical.csv"),
    out_dir: Path = Path("artifacts"),
) -> None:
    setup_logging()
    bot = BetBotProV4()
    print(bot.backtest(historical, out_dir))


@app.command("fetch-live")
def fetch_live(out_dir: Path = Path("data")) -> None:
    setup_logging()
    bot = BetBotProV4()
    print(bot.fetch_live(out_dir))


@app.command("score-live")
def score_live(out_dir: Path = Path("data")) -> None:
    setup_logging()
    bot = BetBotProV4()
    print(bot.score_live(out_dir))


@app.command("run-live")
def run_live(out_dir: Path = Path("data")) -> None:
    setup_logging()
    bot = BetBotProV4()
    fetch = bot.fetch_live(out_dir)
    score = bot.score_live(out_dir)
    print({"fetch": fetch, "score": score})


if __name__ == "__main__":
    app()
