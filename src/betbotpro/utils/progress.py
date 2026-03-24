from __future__ import annotations

import logging
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from rich.console import Console


@dataclass
class TrainProgressReporter:
    total_phases: int = 6
    console: Console = field(default_factory=Console)
    logger: logging.Logger = field(default_factory=lambda: logging.getLogger("betbotpro.progress"))
    log_path: Path | None = None
    start_time: float = field(default_factory=time.perf_counter)
    current_phase: int = 0
    current_phase_name: str = ""
    phase_start_time: float = field(default_factory=time.perf_counter)

    def _elapsed(self) -> float:
        return time.perf_counter() - self.start_time

    def _phase_elapsed(self) -> float:
        return time.perf_counter() - self.phase_start_time

    @staticmethod
    def _fmt_seconds(seconds: float) -> str:
        seconds = max(0, int(seconds))
        mins, sec = divmod(seconds, 60)
        hours, mins = divmod(mins, 60)
        if hours:
            return f"{hours:02d}:{mins:02d}:{sec:02d}"
        return f"{mins:02d}:{sec:02d}"

    def _emit(self, message: str) -> None:
        self.console.print(message)
        self.logger.info(message.replace("[", "").replace("]", ""))
        if self.log_path is not None:
            self.log_path.parent.mkdir(parents=True, exist_ok=True)
            with self.log_path.open("a", encoding="utf-8") as fh:
                fh.write(message + "\n")

    def phase(self, idx: int, name: str, detail: str | None = None) -> None:
        self.current_phase = idx
        self.current_phase_name = name
        self.phase_start_time = time.perf_counter()
        prefix = f"[cyan][{idx}/{self.total_phases}][/cyan] {name}"
        if detail:
            prefix += f" — {detail}"
        prefix += f" | elapsed {self._fmt_seconds(self._elapsed())}"
        self._emit(prefix)

    def update(self, label: str, current: int | None = None, total: int | None = None, extra: dict[str, Any] | None = None) -> None:
        msg = f"[blue]{label}[/blue]"
        if current is not None and total is not None and total > 0:
            pct = current / total
            phase_elapsed = self._phase_elapsed()
            eta = (phase_elapsed / max(current, 1)) * (total - current) if current > 0 else 0.0
            msg += f" {current}/{total} ({pct:.0%}) | phase {self._fmt_seconds(phase_elapsed)} | ETA {self._fmt_seconds(eta)}"
        if extra:
            extras = " | ".join(f"{k}={v}" for k, v in extra.items())
            if extras:
                msg += f" | {extras}"
        self._emit(msg)

    def done(self, detail: str | None = None) -> None:
        msg = f"[green]Hecho[/green] | total {self._fmt_seconds(self._elapsed())}"
        if detail:
            msg += f" | {detail}"
        self._emit(msg)
