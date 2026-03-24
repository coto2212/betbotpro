from __future__ import annotations


def explain_candidate(row: dict) -> str:
    return row.get("reason", "mercado v4 pendiente de explicación detallada")
