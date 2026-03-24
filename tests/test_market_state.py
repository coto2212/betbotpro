from pathlib import Path

from betbotpro.strategy.market_state import market_state_path


def test_market_state_path():
    assert str(market_state_path("artifacts")).endswith("artifacts/market_state/market_state.csv")
