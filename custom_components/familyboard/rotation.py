"""Calcolo dei turni.

Il turno dipende solo dalla data d'inizio: nessun contatore salvato, quindi
riavvii, giorni saltati o Home Assistant spento non sfasano la rotazione.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date, timedelta

from .const import ROTATION_EACH_TIME


@dataclass(frozen=True)
class Chore:
    """Attività ricorrente con le squadre che si alternano."""

    id: str
    name: str
    icon: str
    weekdays: tuple[int, ...]  # 0 = lunedì
    teams: tuple[tuple[str, ...], ...]
    rotation: str
    rotation_weeks: int
    repeat_weeks: int
    start: date
    reminder: str | None = None

    def _week(self, day: date) -> int:
        """Settimane (lunedì-domenica) trascorse da quella d'inizio."""
        monday = day - timedelta(days=day.weekday())
        start_monday = self.start - timedelta(days=self.start.weekday())
        return (monday - start_monday).days // 7

    def is_due(self, day: date) -> bool:
        """True se l'attività va svolta nel giorno indicato."""
        return (
            day >= self.start
            and day.weekday() in self.weekdays
            and self._week(day) % self.repeat_weeks == 0
        )

    def team_index(self, day: date) -> int:
        """Indice della squadra di turno in un giorno in cui l'attività è prevista."""
        # Si contano solo le settimane attive: con "ogni 2 settimane" la rotazione
        # deve avanzare comunque, invece di cadere sempre sulla stessa squadra.
        active_week = self._week(day) // self.repeat_weeks
        if self.rotation == ROTATION_EACH_TIME:
            done_this_week = sum(1 for wd in self.weekdays if wd < day.weekday())
            before_start = sum(1 for wd in self.weekdays if wd < self.start.weekday())
            step = active_week * len(self.weekdays) + done_this_week - before_start
        else:
            step = active_week // self.rotation_weeks
        return step % len(self.teams)
