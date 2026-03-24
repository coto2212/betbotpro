from __future__ import annotations

import os
from pathlib import Path
from typing import Mapping, Optional

import pandas as pd
import requests
from dotenv import load_dotenv


load_dotenv(Path(".env"))


def _get_env(name: str, default: Optional[str] = None) -> Optional[str]:
    value = os.getenv(name)
    if value is None or value == "":
        return default
    return value


def telegram_enabled() -> bool:
    bot_token = _get_env("TELEGRAM_BOT_TOKEN")
    chat_id = _get_env("TELEGRAM_CHAT_ID")
    return bool(bot_token and chat_id)


def _format_market_name(row: pd.Series) -> str:
    family = str(row.get("family", ""))
    selection_key = str(row.get("selection_key", ""))
    line = row.get("line", None)

    if family == "goals_ou":
        if pd.notna(line):
            side = "Over" if selection_key == "over" else "Under"
            return f"{side} {line} Goals"
        return "Goals O/U"

    if family == "match_odds":
        mapping = {
            "home": "Home Win",
            "draw": "Draw",
            "away": "Away Win",
        }
        return mapping.get(selection_key, "Match Odds")

    if family == "draw_no_bet":
        mapping = {
            "home": "Home Draw No Bet",
            "away": "Away Draw No Bet",
        }
        return mapping.get(selection_key, "Draw No Bet")

    if family == "btts":
        return "Both Teams To Score"

    if family == "corners_ou":
        if pd.notna(line):
            side = "Over" if selection_key == "over" else "Under"
            return f"{side} {line} Corners"
        return "Corners O/U"

    return str(row.get("market_id", "unknown"))


def _format_kickoff(raw_value) -> str:
    if pd.isna(raw_value):
        return "-"
    try:
        dt = pd.to_datetime(raw_value, utc=True)
        return dt.strftime("%Y-%m-%d %H:%M UTC")
    except Exception:
        return str(raw_value)


def _coerce_row(data: Mapping | pd.Series | dict) -> pd.Series:
    if isinstance(data, pd.Series):
        return data
    return pd.Series(dict(data))


def _build_pick_message(row: pd.Series) -> str:
    home_team = str(row.get("home_team", "Home"))
    away_team = str(row.get("away_team", "Away"))
    league = str(row.get("league", "-"))
    kickoff = _format_kickoff(row.get("kickoff_utc", ""))
    market_name = _format_market_name(row)

    odds = float(row.get("odds", 0) or 0)
    model_prob = float(row.get("model_prob", 0) or 0)
    implied_prob = float(row.get("implied_prob", 0) or 0)
    edge = float(row.get("edge", 0) or 0)
    ev = float(row.get("ev", 0) or 0)
    stake = row.get("stake", "")

    return (
        f"🔥 {home_team} vs {away_team}\n"
        f"🏆 {league}\n"
        f"🕒 {kickoff}\n\n"
        f"Mercado: {market_name}\n"
        f"Cuota: {odds:.2f}\n"
        f"Prob modelo: {model_prob * 100:.2f}%\n"
        f"Prob implícita: {implied_prob * 100:.2f}%\n"
        f"Edge: {edge * 100:.2f}%\n"
        f"EV: {ev:.4f}\n"
        f"Stake: {stake}"
    )


def format_pick_message(row: Mapping | pd.Series | dict) -> str:
    return _build_pick_message(_coerce_row(row))


def send_telegram_message(text: str) -> dict:
    bot_token = _get_env("TELEGRAM_BOT_TOKEN")
    chat_id = _get_env("TELEGRAM_CHAT_ID")

    if not bot_token or not chat_id:
        return {"ok": False, "reason": "telegram_env_missing"}

    url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
    payload = {
        "chat_id": chat_id,
        "text": text,
    }

    resp = requests.post(url, json=payload, timeout=20)
    try:
        data = resp.json()
    except Exception:
        data = {"ok": False, "status_code": resp.status_code, "text": resp.text}

    return data


def send_pick_notifications(picks_df: pd.DataFrame) -> list[dict]:
    if picks_df is None or picks_df.empty:
        return []

    results = []
    for _, row in picks_df.iterrows():
        msg = _build_pick_message(row)
        results.append(send_telegram_message(msg))
    return results
