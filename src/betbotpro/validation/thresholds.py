from __future__ import annotations


DEFAULT_THRESHOLDS = {
    "min_sample_size_validation": 250,
    "max_brier": 0.26,
    "max_log_loss": 0.62,
    "max_calibration_error": 0.10,
    "min_windows": 3,
}


def decide_quality_status(metrics: dict) -> str:
    n = int(metrics.get("sample_size_validation", 0) or 0)
    brier = float(metrics.get("brier", 999))
    log_loss = float(metrics.get("log_loss", 999))
    cal = float(metrics.get("calibration_error", 999))
    n_windows = int(metrics.get("n_windows", 0) or 0)

    if n < DEFAULT_THRESHOLDS["min_sample_size_validation"]:
        return "training"

    if n_windows < DEFAULT_THRESHOLDS["min_windows"]:
        return "training"

    if (
        brier <= DEFAULT_THRESHOLDS["max_brier"]
        and log_loss <= DEFAULT_THRESHOLDS["max_log_loss"]
        and cal <= DEFAULT_THRESHOLDS["max_calibration_error"]
    ):
        return "validated"

    return "training"


def decide_operational_status(quality_status: str, family: str | None = None) -> str:
    if quality_status != "validated":
        return "live_blocked"

    if family == "corners_ou":
        return "live_blocked"

    return "live_enabled"
