from __future__ import annotations

from enum import Enum


class MarketStatus(str, Enum):
    TRAINING = "training"
    VALIDATED = "validated"
    LIVE_ENABLED = "live_enabled"
    DEGRADED = "degraded"
    DISABLED = "disabled"


class OperationalStatus(str, Enum):
    LIVE_BLOCKED = "live_blocked"
    LIVE_ENABLED = "live_enabled"


class MetricFamily(str, Enum):
    BINARY_PROB = "binary_prob"
    MULTICLASS_PROB = "multiclass_prob"
