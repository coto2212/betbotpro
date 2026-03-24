from __future__ import annotations

from dataclasses import dataclass
from typing import List, Tuple

import pandas as pd


@dataclass
class WalkForwardWindow:
    train_start: pd.Timestamp
    train_end: pd.Timestamp
    valid_start: pd.Timestamp
    valid_end: pd.Timestamp


def _find_date_col(df: pd.DataFrame) -> str:
    for c in ["Date", "date", "match_date", "kickoff", "kickoff_utc"]:
        if c in df.columns:
            return c
    raise ValueError("No se encontró columna de fecha")


def _parse_dates(series: pd.Series) -> pd.Series:
    s = series.astype(str)

    iso_mask = s.str.match(r"^\d{4}-\d{2}-\d{2}$", na=False)
    out = pd.Series(pd.NaT, index=series.index, dtype="datetime64[ns]")

    if iso_mask.any():
        out.loc[iso_mask] = pd.to_datetime(
            s.loc[iso_mask],
            errors="coerce",
            format="%Y-%m-%d",
        )

    if (~iso_mask).any():
        out.loc[~iso_mask] = pd.to_datetime(
            s.loc[~iso_mask],
            errors="coerce",
            dayfirst=True,
        )

    return out


def _prepare_dates(df: pd.DataFrame, date_col: str | None = None) -> tuple[pd.DataFrame, str]:
    out = df.copy()
    dc = date_col or _find_date_col(out)
    out[dc] = _parse_dates(out[dc])
    out = out.dropna(subset=[dc]).sort_values(dc).reset_index(drop=True)
    return out, dc


def build_walkforward_windows(
    df: pd.DataFrame,
    date_col: str | None = None,
    train_days: int = 365 * 2,
    valid_days: int = 120,
    step_days: int = 120,
    min_train_rows: int = 300,
    min_valid_rows: int = 80,
) -> List[WalkForwardWindow]:
    df, dc = _prepare_dates(df, date_col)
    if df.empty:
        return []

    min_date = df[dc].min()
    max_date = df[dc].max()
    cursor = min_date + pd.Timedelta(days=train_days)

    windows: List[WalkForwardWindow] = []

    while cursor + pd.Timedelta(days=valid_days) <= max_date:
        train_start = cursor - pd.Timedelta(days=train_days)
        train_end = cursor
        valid_start = cursor
        valid_end = cursor + pd.Timedelta(days=valid_days)

        train_mask = (df[dc] >= train_start) & (df[dc] < train_end)
        valid_mask = (df[dc] >= valid_start) & (df[dc] < valid_end)

        if train_mask.sum() >= min_train_rows and valid_mask.sum() >= min_valid_rows:
            windows.append(
                WalkForwardWindow(
                    train_start=train_start,
                    train_end=train_end,
                    valid_start=valid_start,
                    valid_end=valid_end,
                )
            )

        cursor = cursor + pd.Timedelta(days=step_days)

    return windows


def split_window(
    df: pd.DataFrame,
    window: WalkForwardWindow,
    date_col: str | None = None,
) -> Tuple[pd.DataFrame, pd.DataFrame]:
    df, dc = _prepare_dates(df, date_col)

    train_df = df[(df[dc] >= window.train_start) & (df[dc] < window.train_end)].copy()
    valid_df = df[(df[dc] >= window.valid_start) & (df[dc] < window.valid_end)].copy()

    return train_df, valid_df
