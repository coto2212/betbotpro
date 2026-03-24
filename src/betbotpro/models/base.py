from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass
class ModelArtifact:
    name: str
    version: str
    payload: Any
