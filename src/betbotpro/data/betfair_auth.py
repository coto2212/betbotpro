from __future__ import annotations

import os
from pathlib import Path

import requests
from dotenv import load_dotenv


load_dotenv(Path(".env"))


class BetfairSession:
    def __init__(self, app_key: str, session_token: str, betting_url: str):
        self.app_key = app_key
        self.session_token = session_token
        self.betting_url = betting_url.rstrip("/")

    @property
    def headers(self) -> dict:
        return {
            "X-Application": self.app_key,
            "X-Authentication": self.session_token,
            "Content-Type": "application/json",
            "Accept": "application/json",
        }


def get_env_required(name: str) -> str:
    value = os.getenv(name)
    if not value:
        raise RuntimeError(f"Falta variable de entorno requerida: {name}")
    return value


def _get_betfair_jurisdiction() -> str:
    jurisdiction = (
        os.getenv("BETFAIR_JURISDICTION")
        or os.getenv("BETFAIR_COUNTRY")
        or "es"
    )
    return jurisdiction.strip().lower()


def _default_login_url_for_jurisdiction(jurisdiction: str) -> str:
    if jurisdiction == "es":
        return "https://identitysso.betfair.es/api/login"
    return "https://identitysso.betfair.com/api/login"


def _default_betting_url_for_jurisdiction(jurisdiction: str) -> str:
    if jurisdiction == "es":
        return "https://api.betfair.com/exchange/betting/rest/v1.0"
    return "https://api.betfair.com/exchange/betting/rest/v1.0"


def login_betfair() -> BetfairSession:
    app_key = get_env_required("BETFAIR_APP_KEY")
    username = get_env_required("BETFAIR_USERNAME")
    password = get_env_required("BETFAIR_PASSWORD")

    jurisdiction = _get_betfair_jurisdiction()

    login_url = os.getenv("BETFAIR_LOGIN_URL")
    if not login_url:
        login_url = _default_login_url_for_jurisdiction(jurisdiction)

    betting_url = os.getenv("BETFAIR_BETTING_URL")
    if not betting_url:
        betting_url = _default_betting_url_for_jurisdiction(jurisdiction)

    resp = requests.post(
        login_url,
        data={"username": username, "password": password},
        headers={
            "X-Application": app_key,
            "Accept": "application/json",
            "Content-Type": "application/x-www-form-urlencoded",
        },
        timeout=30,
    )
    resp.raise_for_status()

    data = resp.json()

    status = data.get("status") or data.get("loginStatus")
    if status != "SUCCESS":
        raise RuntimeError(
            f"Login Betfair falló: {data} | jurisdiction={jurisdiction} | login_url={login_url}"
        )

    token = data.get("token") or data.get("sessionToken")
    if not token:
        raise RuntimeError(f"Betfair no devolvió token de sesión: {data}")

    return BetfairSession(
        app_key=app_key,
        session_token=token,
        betting_url=betting_url,
    )