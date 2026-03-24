from __future__ import annotations

from pathlib import Path
from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict


class RiskSettings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="RISK_")

    bankroll: float = 250.0
    base_kelly_fraction: float = 0.035
    max_stake_pct: float = 0.01
    max_total_exposure_pct: float = 0.04
    max_match_exposure_pct: float = 0.015
    max_market_family_exposure_pct: float = 0.02
    min_edge_pct_points: float = 0.04
    min_ev: float = 0.06
    min_odds: float = 1.45
    max_odds: float = 3.60


class ValidationSettings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="VALIDATION_")

    min_samples_training: int = 250
    min_samples_validated: int = 500
    min_samples_live: int = 800
    max_brier_validated: float = 0.28
    max_brier_live: float = 0.24
    max_log_loss_validated: float = 0.75
    max_log_loss_live: float = 0.68
    min_auc_validated: float = 0.53
    min_auc_live: float = 0.56
    min_accuracy_validated: float = 0.40
    min_accuracy_live: float = 0.46


class ModelSettings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="MODEL_")

    random_state: int = 42
    calibration: Literal["sigmoid", "isotonic"] = "sigmoid"
    goals_lines: tuple[float, ...] = (1.5, 2.5, 3.5, 4.5)
    corners_lines: tuple[float, ...] = (8.5, 9.5)
    min_train_size: int = 600
    retrain_every: int = 120
    max_train_window: int = 3000
    prob_clip_min: float = 0.03
    prob_clip_max: float = 0.92
    multiclass_prob_cap: float = 0.80
    draw_prob_cap: float = 0.42


class AppSettings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    project_name: str = "betbotpro_v4_0_0_market_engine"
    data_dir: str = "data"
    artifacts_dir: str = "artifacts"

    leagues: tuple[str, ...] = ("EPL", "LaLiga", "Eredivisie", "Championship", "BelgianPro")
    active_leagues: tuple[str, ...] = ("LaLiga", "Eredivisie", "BelgianPro")

    telegram_bot_token: str | None = None
    telegram_chat_id: str | None = None

    betfair_app_key: str | None = None
    betfair_username: str | None = None
    betfair_password: str | None = None
    betfair_login_mode: str = "interactive"
    betfair_cert_file: str | None = None
    betfair_key_file: str | None = None
    betfair_jurisdiction: str = "es"

    risk: RiskSettings = RiskSettings()
    validation: ValidationSettings = ValidationSettings()
    model: ModelSettings = ModelSettings()

    @property
    def data_path(self) -> Path:
        return Path(self.data_dir)

    @property
    def artifacts_path(self) -> Path:
        return Path(self.artifacts_dir)


SETTINGS = AppSettings()