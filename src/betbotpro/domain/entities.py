from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(slots=True)
class Fixture:
    fixture_id: str
    kickoff_utc: str
    league: str
    home_team: str
    away_team: str


@dataclass(slots=True)
class MarketCandidate:
    fixture_id: str
    market_id: str
    selection_key: str
    line: float | None
    odds: float
    implied_prob: float
    raw_model_prob: float
    calibrated_prob: float
    edge: float
    ev: float


@dataclass(slots=True)
class MarketStateRecord:
    market_id: str
    family: str
    selection_key: str
    line: float | None
    quality_status: str
    operational_status: str
    live_enabled: bool
    sample_size_validation: int
    notes: str = ""


@dataclass(slots=True)
class ValidationResult:
    market_id: str
    sample_size: int
    brier: float | None = None
    log_loss: float | None = None
    roc_auc: float | None = None
    accuracy: float | None = None
    calibration_error: float | None = None
    roi_proxy: float | None = None
    extra: dict[str, Any] | None = None
