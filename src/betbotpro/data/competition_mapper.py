from __future__ import annotations

from dataclasses import dataclass
import re
import unicodedata


def _norm_text(text: str) -> str:
    text = str(text or "").strip().lower()
    text = unicodedata.normalize("NFKD", text)
    text = "".join(ch for ch in text if not unicodedata.combining(ch))
    text = re.sub(r"[^a-z0-9]+", " ", text)
    return re.sub(r"\s+", " ", text).strip()


ALIASES: dict[str, tuple[str, ...]] = {
    "EPL": ("premier league", "english premier league", "england premier league", "epl"),
    "Championship": ("championship", "english championship", "sky bet championship", "efl championship"),
    "LaLiga": ("laliga", "la liga", "spanish la liga", "primera division", "laliga ea sports"),
    "Eredivisie": ("eredivisie", "dutch eredivisie", "netherlands eredivisie"),
    "BelgianPro": ("belgian pro", "belgian pro league", "pro league", "jupiler pro league"),
}

def canonical_competition_name(raw_name: str) -> str | None:
    text = _norm_text(raw_name)
    if not text:
        return None
    for canonical, patterns in ALIASES.items():
        if text == canonical.lower():
            return canonical
        for pattern in patterns:
            if pattern in text:
                return canonical
    return None
