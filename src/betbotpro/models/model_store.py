from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from betbotpro.config import SETTINGS


def build_manifest(**artifacts: Any) -> dict:
    return {
        "project": SETTINGS.project_name,
        "version": "4.1.0",
        "generated_at_utc": datetime.now(timezone.utc).replace(microsecond=0).isoformat(),
        "artifacts": artifacts,
    }


def save_manifest(manifest: dict, path: str | Path) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")


def load_manifest(path: str | Path) -> dict:
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"No existe manifest: {path}")
    return json.loads(path.read_text(encoding="utf-8"))
