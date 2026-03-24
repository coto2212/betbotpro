from __future__ import annotations

import pandas as pd


def _safe_series(df: pd.DataFrame, col: str, default: float = 0.0) -> pd.Series:
    aliases = {
        "FTHG": ["FTHG", "goals_home"],
        "FTAG": ["FTAG", "goals_away"],
        "HC": ["HC", "corners_home"],
        "AC": ["AC", "corners_away"],
    }
    for candidate in aliases.get(col, [col]):
        if candidate in df.columns:
            return pd.to_numeric(df[candidate], errors="coerce").fillna(default)
    return pd.Series(default, index=df.index, dtype=float)


def _goals_total(df: pd.DataFrame) -> pd.Series:
    return _safe_series(df, "FTHG") + _safe_series(df, "FTAG")


def _corners_total(df: pd.DataFrame) -> pd.Series:
    return _safe_series(df, "HC") + _safe_series(df, "AC")


def target_goals_over(df: pd.DataFrame, line: float) -> pd.Series:
    return (_goals_total(df) > float(line)).astype(int)


def target_goals_under(df: pd.DataFrame, line: float) -> pd.Series:
    return (_goals_total(df) < float(line)).astype(int)


def target_btts_yes(df: pd.DataFrame) -> pd.Series:
    return ((_safe_series(df, "FTHG") > 0) & (_safe_series(df, "FTAG") > 0)).astype(int)


def target_match_home(df: pd.DataFrame) -> pd.Series:
    return (_safe_series(df, "FTHG") > _safe_series(df, "FTAG")).astype(int)


def target_match_draw(df: pd.DataFrame) -> pd.Series:
    return (_safe_series(df, "FTHG") == _safe_series(df, "FTAG")).astype(int)


def target_match_away(df: pd.DataFrame) -> pd.Series:
    return (_safe_series(df, "FTHG") < _safe_series(df, "FTAG")).astype(int)


def target_dnb_home(df: pd.DataFrame) -> pd.Series:
    return (_safe_series(df, "FTHG") > _safe_series(df, "FTAG")).astype(int)


def target_dnb_away(df: pd.DataFrame) -> pd.Series:
    return (_safe_series(df, "FTHG") < _safe_series(df, "FTAG")).astype(int)


def target_corners_over(df: pd.DataFrame, line: float) -> pd.Series:
    return (_corners_total(df) > float(line)).astype(int)


def target_corners_under(df: pd.DataFrame, line: float) -> pd.Series:
    return (_corners_total(df) < float(line)).astype(int)


def build_target_for_market_row(df: pd.DataFrame, market_row: pd.Series) -> pd.Series:
    target_builder = str(market_row.get("target_builder", ""))
    line = market_row.get("line", None)

    if target_builder == "target_goals_over":
        return target_goals_over(df, float(line))
    if target_builder == "target_goals_under":
        return target_goals_under(df, float(line))
    if target_builder == "target_btts_yes":
        return target_btts_yes(df)
    if target_builder == "target_match_home":
        return target_match_home(df)
    if target_builder == "target_match_draw":
        return target_match_draw(df)
    if target_builder == "target_match_away":
        return target_match_away(df)
    if target_builder == "target_dnb_home":
        return target_dnb_home(df)
    if target_builder == "target_dnb_away":
        return target_dnb_away(df)
    if target_builder == "target_corners_over":
        return target_corners_over(df, float(line))
    if target_builder == "target_corners_under":
        return target_corners_under(df, float(line))
    raise ValueError(f"target_builder no soportado: {target_builder}")
