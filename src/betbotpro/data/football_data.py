from __future__ import annotations

import logging
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

import pandas as pd
import requests

LOGGER = logging.getLogger(__name__)

BASE_URL = "https://www.football-data.co.uk/mmz4281"

DIV_BY_LEAGUE: dict[str, str] = {
    "EPL": "E0",
    "Championship": "E1",
    "LaLiga": "SP1",
    "Eredivisie": "N1",
    "BelgianPro": "B1",
}

REQUIRED_STATS = ["Date", "HomeTeam", "AwayTeam", "FTHG", "FTAG", "HC", "AC", "HS", "AS"]

# Optional bookmaker/market columns frequently present (not always)
OPTIONAL_OU25 = [
    "Avg>2.5",
    "Avg<2.5",
    "B365>2.5",
    "B365<2.5",
    "P>2.5",
    "P<2.5",
]


@dataclass(slots=True)
class BuildReport:
    rows: int
    seasons: list[str]
    leagues: list[str]
    skipped: list[str]


class FootballDataClient:
    def __init__(self, cache_dir: str | Path = "data/cache/football_data") -> None:
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self.session = requests.Session()
        self.session.headers.update({"User-Agent": "betbotpro/2.0"})

    @staticmethod
    def default_seasons(seasons_back: int = 5, now: datetime | None = None) -> list[str]:
        dt = now or datetime.utcnow()
        start_year = dt.year if dt.month >= 7 else dt.year - 1
        seasons: list[str] = []
        for i in range(seasons_back):
            s = start_year - i
            e = (s + 1) % 100
            seasons.append(f"{s % 100:02d}{e:02d}")
        return seasons

    def fetch_division(self, season_code: str, div_code: str, force: bool = False) -> pd.DataFrame | None:
        url = f"{BASE_URL}/{season_code}/{div_code}.csv"
        cache_file = self.cache_dir / f"{season_code}_{div_code}.csv"

        if cache_file.exists() and not force:
            try:
                return pd.read_csv(cache_file)
            except Exception as exc:  # noqa: BLE001
                LOGGER.warning("Cache corrupta %s: %s", cache_file, exc)

        try:
            r = self.session.get(url, timeout=30)
            if r.status_code != 200 or not r.text.strip():
                return None
            cache_file.write_text(r.text, encoding="utf-8")
            return pd.read_csv(cache_file)
        except requests.RequestException as exc:
            LOGGER.warning("Error descargando %s: %s", url, exc)
            return None

    def build_historical(
        self,
        output_csv: str | Path,
        leagues: list[str],
        seasons: list[str] | None = None,
        force: bool = False,
    ) -> BuildReport:
        seasons = seasons or self.default_seasons()
        frames: list[pd.DataFrame] = []
        skipped: list[str] = []

        for league in leagues:
            div = DIV_BY_LEAGUE.get(league)
            if not div:
                continue
            for season in seasons:
                df = self.fetch_division(season, div, force=force)
                if df is None:
                    skipped.append(f"{season}:{div}")
                    continue
                norm = self._normalize(df, league, season)
                if norm.empty:
                    skipped.append(f"{season}:{div}")
                    continue
                frames.append(norm)
                LOGGER.info("%s %s -> %d filas", league, season, len(norm))

        if not frames:
            raise RuntimeError("No se pudo descargar ningún histórico válido.")

        out = pd.concat(frames, ignore_index=True)
        out = out.drop_duplicates(subset=["date", "league", "home", "away"]).sort_values(
            ["date", "league", "home", "away"]
        )
        Path(output_csv).parent.mkdir(parents=True, exist_ok=True)
        out.to_csv(output_csv, index=False)

        return BuildReport(
            rows=len(out),
            seasons=seasons,
            leagues=[l for l in leagues if l in DIV_BY_LEAGUE],
            skipped=skipped,
        )

    def _normalize(self, df: pd.DataFrame, league: str, season: str) -> pd.DataFrame:
        missing = [c for c in REQUIRED_STATS if c not in df.columns]
        if missing:
            LOGGER.warning("%s %s sin columnas %s", league, season, missing)
            return pd.DataFrame()

        keep = REQUIRED_STATS + [c for c in OPTIONAL_OU25 if c in df.columns]
        work = df[keep].copy()

        work.rename(
            columns={
                "Date": "date",
                "HomeTeam": "home",
                "AwayTeam": "away",
                "FTHG": "goals_home",
                "FTAG": "goals_away",
                "HC": "corners_home",
                "AC": "corners_away",
                "HS": "shots_home",
                "AS": "shots_away",
            },
            inplace=True,
        )

        # football-data date format is typically dd/mm/yy
        work["date"] = pd.to_datetime(work["date"], dayfirst=True, errors="coerce")
        work["league"] = league
        work["season_code"] = season

        numeric_cols = [
            "goals_home",
            "goals_away",
            "corners_home",
            "corners_away",
            "shots_home",
            "shots_away",
        ]
        for col in numeric_cols:
            work[col] = pd.to_numeric(work[col], errors="coerce")

        for col in [c for c in OPTIONAL_OU25 if c in work.columns]:
            work[col] = pd.to_numeric(work[col], errors="coerce")

        work = work.dropna(
            subset=["date", "home", "away", "corners_home", "corners_away", "shots_home", "shots_away"]
        )
        work["date"] = work["date"].dt.strftime("%Y-%m-%d")

        return work
