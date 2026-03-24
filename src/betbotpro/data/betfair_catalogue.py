from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Iterable

import pandas as pd
import requests

from betbotpro.data.betfair_auth import BetfairSession


SUPPORTED_MARKET_TYPES = [
    "OVER_UNDER_25",
    "OVER_UNDER_35",
    "OVER_UNDER_45",
    "MATCH_ODDS",
    "DRAW_NO_BET",
    "BOTH_TEAMS_TO_SCORE",
]


def _post_betting(session: BetfairSession, method: str, payload: dict) -> list | dict:
    url = f"{session.betting_url}/{method}/"
    resp = requests.post(url, json=payload, headers=session.headers, timeout=30)
    resp.raise_for_status()
    return resp.json()


def _safe_post_betting(session: BetfairSession, method: str, payload: dict):
    try:
        return _post_betting(session, method, payload)
    except requests.HTTPError as exc:
        response_text = ""
        status_code = None
        try:
            status_code = exc.response.status_code
            response_text = exc.response.text
        except Exception:
            pass
        return {
            "__http_error__": True,
            "status_code": status_code,
            "response_text": response_text,
            "payload": payload,
        }


def _is_too_much_data_error(data: object) -> bool:
    if not isinstance(data, dict):
        return False
    if not data.get("__http_error__"):
        return False
    text = str(data.get("response_text", ""))
    return "TOO_MUCH_DATA" in text


def _build_catalogue_payload(
    start_time: datetime,
    end_time: datetime,
    max_results: int,
    use_market_type_filter: bool,
) -> dict:
    filter_obj = {
        "eventTypeIds": ["1"],  # Soccer
        "marketStartTime": {
            "from": start_time.isoformat().replace("+00:00", "Z"),
            "to": end_time.isoformat().replace("+00:00", "Z"),
        },
    }

    if use_market_type_filter:
        filter_obj["marketTypeCodes"] = SUPPORTED_MARKET_TYPES

    return {
        "filter": filter_obj,
        "marketProjection": [
            "EVENT",
            "COMPETITION",
            "RUNNER_DESCRIPTION",
            "MARKET_START_TIME",
            "MARKET_DESCRIPTION",
        ],
        "sort": "FIRST_TO_START",
        "maxResults": str(max_results),
        "locale": "en",
    }


def _fetch_catalogue_window(
    session: BetfairSession,
    start_time: datetime,
    end_time: datetime,
    max_results: int,
    use_market_type_filter: bool,
    min_window_minutes: int = 60,
) -> list[dict]:
    payload = _build_catalogue_payload(
        start_time=start_time,
        end_time=end_time,
        max_results=max_results,
        use_market_type_filter=use_market_type_filter,
    )

    data = _safe_post_betting(session, "listMarketCatalogue", payload)

    # Primer fallback: quitar marketTypeCodes si esa variante falla
    if isinstance(data, dict) and data.get("__http_error__") and use_market_type_filter:
        payload_no_type = _build_catalogue_payload(
            start_time=start_time,
            end_time=end_time,
            max_results=max_results,
            use_market_type_filter=False,
        )
        data = _safe_post_betting(session, "listMarketCatalogue", payload_no_type)

    # Si sigue siendo TOO_MUCH_DATA, partir la ventana por la mitad
    if _is_too_much_data_error(data):
        window_minutes = int((end_time - start_time).total_seconds() // 60)
        if window_minutes <= min_window_minutes:
            raise RuntimeError(
                "Betfair listMarketCatalogue devolvió TOO_MUCH_DATA incluso con "
                f"ventana mínima de {window_minutes} minutos. "
                f"response={data.get('response_text')}"
            )

        midpoint = start_time + (end_time - start_time) / 2
        left = _fetch_catalogue_window(
            session=session,
            start_time=start_time,
            end_time=midpoint,
            max_results=max_results,
            use_market_type_filter=use_market_type_filter,
            min_window_minutes=min_window_minutes,
        )
        right = _fetch_catalogue_window(
            session=session,
            start_time=midpoint,
            end_time=end_time,
            max_results=max_results,
            use_market_type_filter=use_market_type_filter,
            min_window_minutes=min_window_minutes,
        )
        return left + right

    if isinstance(data, dict) and data.get("__http_error__"):
        raise RuntimeError(
            "Betfair listMarketCatalogue falló. "
            f"status={data.get('status_code')} "
            f"response={data.get('response_text')}"
        )

    if not data:
        return []

    if not isinstance(data, list):
        raise RuntimeError(f"Respuesta inesperada de listMarketCatalogue: {data}")

    return data


def fetch_market_catalogue(
    session: BetfairSession,
    hours_ahead: int = 168,
    max_results: int = 1000,
    use_market_type_filter: bool = True,
) -> pd.DataFrame:
    now = datetime.now(timezone.utc)
    to_time = now + timedelta(hours=hours_ahead)

    raw_markets = _fetch_catalogue_window(
        session=session,
        start_time=now,
        end_time=to_time,
        max_results=max_results,
        use_market_type_filter=use_market_type_filter,
        min_window_minutes=60,
    )

    rows = []
    for m in raw_markets:
        event = m.get("event") or {}
        competition = m.get("competition") or {}
        runners = m.get("runners") or []
        description = m.get("description") or {}

        market_type = description.get("marketType")
        if market_type not in SUPPORTED_MARKET_TYPES:
            continue

        rows.append(
            {
                "betfair_market_id": m.get("marketId"),
                "betfair_market_type": market_type,
                "market_name": m.get("marketName"),
                "market_start_time": m.get("marketStartTime"),
                "event_id": event.get("id"),
                "event_name": event.get("name"),
                "competition_id": competition.get("id"),
                "competition_name": competition.get("name"),
                "runners_json": runners,
            }
        )

    df = pd.DataFrame(rows)
    if df.empty:
        return df

    return (
        df.drop_duplicates(subset=["betfair_market_id"])
        .sort_values(["market_start_time", "betfair_market_id"], ascending=[True, True])
        .reset_index(drop=True)
    )


def fetch_market_types_diagnostic(
    session: BetfairSession,
    hours_ahead: int = 168,
) -> pd.DataFrame:
    now = datetime.now(timezone.utc)
    to_time = now + timedelta(hours=hours_ahead)

    payload = {
        "filter": {
            "eventTypeIds": ["1"],
            "marketStartTime": {
                "from": now.isoformat().replace("+00:00", "Z"),
                "to": to_time.isoformat().replace("+00:00", "Z"),
            },
        },
        "locale": "en",
    }

    data = _post_betting(session, "listMarketTypes", payload)
    if not data:
        return pd.DataFrame(columns=["market_type", "market_count"])

    rows = []
    for x in data:
        market_type = x.get("marketType") or x.get("marketTypeCode")
        market_count = x.get("marketCount")
        rows.append(
            {
                "market_type": market_type,
                "market_count": market_count,
            }
        )

    return pd.DataFrame(rows).sort_values("market_count", ascending=False).reset_index(drop=True)


def _chunked(values: Iterable[str], size: int):
    values = list(values)
    for i in range(0, len(values), size):
        yield values[i : i + size]


def fetch_market_books(session: BetfairSession, market_ids: list[str]) -> pd.DataFrame:
    if not market_ids:
        return pd.DataFrame()

    all_rows = []

    for chunk in _chunked(market_ids, 25):
        payload = {
            "marketIds": chunk,
            "priceProjection": {
                "priceData": ["EX_BEST_OFFERS"],
                "virtualise": True,
            },
            "orderProjection": "EXECUTABLE",
            "matchProjection": "ROLLED_UP_BY_PRICE",
        }

        data = _post_betting(session, "listMarketBook", payload)
        for book in data:
            for runner in book.get("runners", []) or []:
                ex = runner.get("ex") or {}
                atb = ex.get("availableToBack") or []
                atl = ex.get("availableToLay") or []
                best_back = atb[0]["price"] if atb else None
                best_lay = atl[0]["price"] if atl else None

                all_rows.append(
                    {
                        "betfair_market_id": book.get("marketId"),
                        "selection_id": runner.get("selectionId"),
                        "handicap": runner.get("handicap"),
                        "runner_status": runner.get("status"),
                        "best_back_price": best_back,
                        "best_lay_price": best_lay,
                    }
                )

    return pd.DataFrame(all_rows)