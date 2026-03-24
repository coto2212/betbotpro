from __future__ import annotations

from pathlib import Path

from betbotpro.pipeline_backtest import run_backtest
from betbotpro.pipeline_live import fetch_live_snapshot, score_live
from betbotpro.pipeline_train import run_train


class BetBotProV4:
    def train(self, historical: Path, out_dir: Path) -> dict:
        return run_train(historical, out_dir)

    def backtest(self, historical: Path, out_dir: Path) -> dict:
        return run_backtest(historical, out_dir)

    def fetch_live(self, out_dir: Path) -> dict:
        return fetch_live_snapshot(out_dir)

    def score_live(self, out_dir: Path) -> dict:
        return score_live(out_dir)