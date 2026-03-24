from __future__ import annotations

from pathlib import Path

import pandas as pd


def market_state_path(base: str = "artifacts") -> Path:
    return Path(base) / "market_state" / "market_state.csv"


def load_market_state(base: str = "artifacts") -> pd.DataFrame:
    path = market_state_path(base)
    if not path.exists():
        return pd.DataFrame()
    return pd.read_csv(path)
