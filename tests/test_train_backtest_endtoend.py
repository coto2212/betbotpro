from pathlib import Path

from betbotpro.pipeline_backtest import run_backtest
from betbotpro.pipeline_train import run_train


def test_train_and_backtest_end_to_end(tmp_path: Path):
    train = run_train(Path("data/historical.csv"), tmp_path / "artifacts")
    backtest = run_backtest(Path("data/historical.csv"), tmp_path / "artifacts")
    assert Path(train["goals_model_json"]).exists()
    assert Path(train["match_odds_model_json"]).exists()
    assert Path(train["calibrators_json"]).exists()
    assert Path(backtest["backtest_report_md"]).exists()
