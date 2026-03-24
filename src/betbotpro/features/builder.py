from __future__ import annotations

from collections import defaultdict, deque
from dataclasses import dataclass
from typing import Deque

import numpy as np
import pandas as pd

# Unified feature set for all markets
FEATURES = [
    "elo_diff",
    "home_elo",
    "away_elo",
    "home_goals_for_h5",
    "home_goals_against_h5",
    "away_goals_for_a5",
    "away_goals_against_a5",
    "home_corners_for_h5",
    "home_corners_against_h5",
    "away_corners_for_a5",
    "away_corners_against_a5",
    "home_shots_for_h5",
    "home_shots_against_h5",
    "away_shots_for_a5",
    "away_shots_against_a5",
    "expected_goals_total",
    "expected_corners_total",
    "league_avg_goals",
    "league_avg_corners",
    "form_diff_5",
]


@dataclass
class LeagueRolling:
    window: int = 40

    def __post_init__(self) -> None:
        self.goals: dict[str, Deque[float]] = defaultdict(lambda: deque(maxlen=self.window))
        self.corners: dict[str, Deque[float]] = defaultdict(lambda: deque(maxlen=self.window))

    def update(self, league: str, goals_total: float, corners_total: float) -> None:
        league = league or "GLOBAL"
        self.goals[league].append(float(goals_total))
        self.corners[league].append(float(corners_total))

    def get(self, league: str) -> tuple[float, float]:
        league = league or "GLOBAL"
        g = float(np.mean(self.goals[league])) if self.goals[league] else 2.6
        c = float(np.mean(self.corners[league])) if self.corners[league] else 9.7
        return g, c


class FeatureBuilder:
    def __init__(self, window: int = 5) -> None:
        self.window = window

        self.elo: dict[str, float] = defaultdict(lambda: 1500.0)
        self.league_roll = LeagueRolling(window=40)

        self.h_goals_for: dict[str, Deque[float]] = defaultdict(lambda: deque(maxlen=window))
        self.h_goals_against: dict[str, Deque[float]] = defaultdict(lambda: deque(maxlen=window))
        self.a_goals_for: dict[str, Deque[float]] = defaultdict(lambda: deque(maxlen=window))
        self.a_goals_against: dict[str, Deque[float]] = defaultdict(lambda: deque(maxlen=window))

        self.h_corners_for: dict[str, Deque[float]] = defaultdict(lambda: deque(maxlen=window))
        self.h_corners_against: dict[str, Deque[float]] = defaultdict(lambda: deque(maxlen=window))
        self.a_corners_for: dict[str, Deque[float]] = defaultdict(lambda: deque(maxlen=window))
        self.a_corners_against: dict[str, Deque[float]] = defaultdict(lambda: deque(maxlen=window))

        self.h_shots_for: dict[str, Deque[float]] = defaultdict(lambda: deque(maxlen=window))
        self.h_shots_against: dict[str, Deque[float]] = defaultdict(lambda: deque(maxlen=window))
        self.a_shots_for: dict[str, Deque[float]] = defaultdict(lambda: deque(maxlen=window))
        self.a_shots_against: dict[str, Deque[float]] = defaultdict(lambda: deque(maxlen=window))

        self.h_points: dict[str, Deque[float]] = defaultdict(lambda: deque(maxlen=window))
        self.a_points: dict[str, Deque[float]] = defaultdict(lambda: deque(maxlen=window))

    def features_for(self, row: pd.Series) -> dict[str, float]:
        home = str(row["home"])
        away = str(row["away"])
        league = str(row.get("league", "GLOBAL"))

        hg_for = _mean(self.h_goals_for[home])
        hg_against = _mean(self.h_goals_against[home])
        ag_for = _mean(self.a_goals_for[away])
        ag_against = _mean(self.a_goals_against[away])

        hc_for = _mean(self.h_corners_for[home])
        hc_against = _mean(self.h_corners_against[home])
        ac_for = _mean(self.a_corners_for[away])
        ac_against = _mean(self.a_corners_against[away])

        hs_for = _mean(self.h_shots_for[home])
        hs_against = _mean(self.h_shots_against[home])
        as_for = _mean(self.a_shots_for[away])
        as_against = _mean(self.a_shots_against[away])

        league_avg_goals, league_avg_corners = self.league_roll.get(league)

        expected_goals_total = max(0.1, 0.55 * (hg_for + ag_for) + 0.45 * (hg_against + ag_against))
        expected_corners_total = max(0.1, 0.55 * (hc_for + ac_for) + 0.45 * (hc_against + ac_against))

        form_diff = _mean(self.h_points[home]) - _mean(self.a_points[away])

        home_elo = self.elo[home]
        away_elo = self.elo[away]

        return {
            "elo_diff": home_elo - away_elo,
            "home_elo": home_elo,
            "away_elo": away_elo,
            "home_goals_for_h5": hg_for,
            "home_goals_against_h5": hg_against,
            "away_goals_for_a5": ag_for,
            "away_goals_against_a5": ag_against,
            "home_corners_for_h5": hc_for,
            "home_corners_against_h5": hc_against,
            "away_corners_for_a5": ac_for,
            "away_corners_against_a5": ac_against,
            "home_shots_for_h5": hs_for,
            "home_shots_against_h5": hs_against,
            "away_shots_for_a5": as_for,
            "away_shots_against_a5": as_against,
            "expected_goals_total": expected_goals_total,
            "expected_corners_total": expected_corners_total,
            "league_avg_goals": league_avg_goals,
            "league_avg_corners": league_avg_corners,
            "form_diff_5": form_diff,
        }

    def update(self, row: pd.Series) -> None:
        home = str(row["home"])
        away = str(row["away"])
        league = str(row.get("league", "GLOBAL"))

        gh = float(row.get("goals_home", 0.0))
        ga = float(row.get("goals_away", 0.0))
        ch = float(row.get("corners_home", 0.0))
        ca = float(row.get("corners_away", 0.0))
        sh = float(row.get("shots_home", 0.0))
        sa = float(row.get("shots_away", 0.0))

        self.h_goals_for[home].append(gh)
        self.h_goals_against[home].append(ga)
        self.a_goals_for[away].append(ga)
        self.a_goals_against[away].append(gh)

        self.h_corners_for[home].append(ch)
        self.h_corners_against[home].append(ca)
        self.a_corners_for[away].append(ca)
        self.a_corners_against[away].append(ch)

        self.h_shots_for[home].append(sh)
        self.h_shots_against[home].append(sa)
        self.a_shots_for[away].append(sa)
        self.a_shots_against[away].append(sh)

        self.h_points[home].append(_points(gh, ga))
        self.a_points[away].append(_points(ga, gh))

        self.league_roll.update(league, goals_total=gh + ga, corners_total=ch + ca)
        self._update_elo(home, away, gh, ga)

    def build_frame(self, df: pd.DataFrame) -> pd.DataFrame:
        df = df.copy()
        df["date"] = pd.to_datetime(df["date"], errors="coerce")
        df = df.sort_values("date").reset_index(drop=True)

        feats = []
        for _, row in df.iterrows():
            feats.append(self.features_for(row))
            self.update(row)
        feat_df = pd.DataFrame.from_records(feats)
        return pd.concat([df, feat_df], axis=1)

    def _update_elo(self, home: str, away: str, gh: float, ga: float, k: float = 20.0) -> None:
        expected_home = 1.0 / (1.0 + 10 ** ((self.elo[away] - self.elo[home]) / 400))
        actual_home = 1.0 if gh > ga else 0.5 if gh == ga else 0.0
        delta = k * (actual_home - expected_home)
        self.elo[home] += delta
        self.elo[away] -= delta


def _mean(values: Deque[float]) -> float:
    return float(np.mean(values)) if values else 0.0


def _points(goals_for: float, goals_against: float) -> float:
    if goals_for > goals_against:
        return 3.0
    if goals_for == goals_against:
        return 1.0
    return 0.0
