from __future__ import annotations

import pandas as pd


MAX_ALLOWED_ODDS = 4.20


def _is_conflicting_with_selected(row: pd.Series, selected: list[dict]) -> bool:
    fixture_id = row.get("fixture_id")
    for s in selected:
        if s.get("fixture_id") == fixture_id:
            return True
    return False


def _is_temporarily_blocked(row: pd.Series) -> bool:
    market_id = str(row.get("market_id", ""))
    odds = pd.to_numeric(row.get("odds"), errors="coerce")

    if pd.notna(odds):
        if odds < float(row.get("policy_min_odds", 1.01) or 1.01):
            return True
        if odds > float(row.get("policy_max_odds", MAX_ALLOWED_ODDS) or MAX_ALLOWED_ODDS):
            return True
        if market_id in {"goals_ou_over_4_5", "goals_ou_under_4_5"}:
            return True
        if market_id == "goals_ou_over_3_5" and odds > 3.45:
            return True
        if market_id == "match_odds_draw" and odds > 3.60:
            return True
    return False


def _legacy_select(df: pd.DataFrame, limit: int) -> pd.DataFrame:
    if "selection_score" in df.columns:
        return df.sort_values("selection_score", ascending=False).head(limit).reset_index(drop=True)
    return df.head(limit).reset_index(drop=True)


def select_top_candidates(
    candidates_df: pd.DataFrame,
    min_edge: float = 0.01,
    min_ev: float = 0.01,
    max_picks: int = 3,
    max_per_family: int = 2,
    max_per_fixture: int = 1,
    limit: int | None = None,
) -> pd.DataFrame:
    if candidates_df is None or candidates_df.empty:
        return pd.DataFrame()

    df = candidates_df.copy()

    required = {"edge", "ev", "odds", "model_prob"}
    if not required.issubset(df.columns):
        return _legacy_select(df, limit or max_picks)

    numeric_cols = [
        "edge", "ev", "odds", "model_prob", "brier", "calibration_error", "roi",
        "positive_window_rate", "objective_score", "policy_min_edge", "policy_min_ev",
        "policy_min_model_prob", "policy_min_odds", "policy_max_odds", "window_brier_std",
    ]
    for col in numeric_cols:
        if col in df.columns:
            df[col] = pd.to_numeric(df.get(col), errors="coerce")

    df = df.dropna(subset=["edge", "ev", "odds", "model_prob"])

    if "league_supported" in df.columns:
        df = df[df["league_supported"] == True].copy()

    if "model_coverage_ok" in df.columns:
        df = df[df["model_coverage_ok"] == True].copy()

    if "live_enabled" in df.columns:
        df = df[df["live_enabled"] == True].copy()

    df = df[(df["odds"] > 1.01) & (df["odds"] <= MAX_ALLOWED_ODDS)].copy()

    effective_min_edge = float(df["policy_min_edge"].dropna().median()) if "policy_min_edge" in df.columns and df["policy_min_edge"].notna().any() else float(min_edge)
    effective_min_ev = float(df["policy_min_ev"].dropna().median()) if "policy_min_ev" in df.columns and df["policy_min_ev"].notna().any() else float(min_ev)
    effective_min_model_prob = float(df["policy_min_model_prob"].dropna().median()) if "policy_min_model_prob" in df.columns and df["policy_min_model_prob"].notna().any() else 0.50
    effective_min_market_roi = float(df["policy_min_market_roi"].dropna().median()) if "policy_min_market_roi" in df.columns and df["policy_min_market_roi"].notna().any() else -0.05
    effective_min_odds = float(df["policy_min_odds"].dropna().median()) if "policy_min_odds" in df.columns and df["policy_min_odds"].notna().any() else 1.01
    effective_allowed_leagues: set[str] | None = None
    if "policy_allowed_leagues" in df.columns and df["policy_allowed_leagues"].notna().any():
        league_tokens: list[str] = []
        for raw in df["policy_allowed_leagues"].dropna().astype(str).tolist():
            league_tokens.extend([token.strip() for token in raw.split("|") if token.strip()])
        if league_tokens:
            effective_allowed_leagues = set(league_tokens)

    effective_market_scope = None
    if "policy_market_scope" in df.columns and df["policy_market_scope"].notna().any():
        scope_counts = df["policy_market_scope"].astype(str).value_counts()
        if not scope_counts.empty:
            top_scope = str(scope_counts.index[0])
            if top_scope != "all":
                effective_market_scope = top_scope

    df = df[(df["odds"] >= effective_min_odds) & (df["edge"] >= effective_min_edge) & (df["ev"] >= effective_min_ev) & (df["model_prob"] >= effective_min_model_prob)].copy()
    if effective_market_scope is not None and "market_id" in df.columns:
        df = df[df["market_id"].astype(str) == effective_market_scope].copy()
    if effective_allowed_leagues is not None and "league" in df.columns:
        df = df[df["league"].astype(str).isin(effective_allowed_leagues)].copy()
    if "roi" in df.columns:
        df = df[pd.to_numeric(df["roi"], errors="coerce").fillna(0.0) >= effective_min_market_roi].copy()

    if "brier" in df.columns:
        df = df[df["brier"].fillna(0.99) <= 0.30].copy()
    if "calibration_error" in df.columns:
        df = df[df["calibration_error"].fillna(0.99) <= 0.14].copy()

    if df.empty:
        return pd.DataFrame()

    df["market_roi"] = pd.to_numeric(df.get("roi", 0.0), errors="coerce").fillna(0.0)
    df["positive_window_rate"] = pd.to_numeric(df.get("positive_window_rate", 0.0), errors="coerce").fillna(0.0)
    df["brier"] = pd.to_numeric(df.get("brier", 0.25), errors="coerce").fillna(0.25)
    df["calibration_error"] = pd.to_numeric(df.get("calibration_error", 0.10), errors="coerce").fillna(0.10)
    df["objective_score"] = pd.to_numeric(df.get("objective_score", 0.0), errors="coerce").fillna(0.0)
    df["window_brier_std"] = pd.to_numeric(df.get("window_brier_std", 0.0), errors="coerce").fillna(0.0)

    df["score"] = (
        (df["ev"] * 0.30)
        + (df["edge"] * 0.22)
        + (df["market_roi"] * 0.18)
        + (df["positive_window_rate"] * 0.12)
        + ((1.0 - df["brier"]) * 0.08)
        + (df["objective_score"] * 0.04)
        + ((1.0 / df["odds"]) * 0.06)
        - (df["calibration_error"] * 0.10)
        - (df["window_brier_std"] * 0.06)
    )

    df = df.sort_values(["score", "ev", "edge"], ascending=[False, False, False]).reset_index(drop=True)

    selected_rows: list[dict] = []
    family_counts: dict[str, int] = {}
    fixture_counts: dict[str, int] = {}

    effective_max = int(limit or max_picks)

    for _, row in df.iterrows():
        if _is_temporarily_blocked(row):
            continue

        family = str(row.get("family", "unknown"))
        fixture_id = str(row.get("fixture_id", "unknown"))

        if family_counts.get(family, 0) >= max_per_family:
            continue
        if fixture_counts.get(fixture_id, 0) >= max_per_fixture:
            continue
        if _is_conflicting_with_selected(row, selected_rows):
            continue

        selected_rows.append(row.to_dict())
        family_counts[family] = family_counts.get(family, 0) + 1
        fixture_counts[fixture_id] = fixture_counts.get(fixture_id, 0) + 1

        if len(selected_rows) >= effective_max:
            break

    if not selected_rows:
        return pd.DataFrame()

    return pd.DataFrame(selected_rows).reset_index(drop=True)
