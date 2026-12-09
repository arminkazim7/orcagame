"""Timed optional Tide Trials layered over selected campaign stages."""
from __future__ import annotations

from dataclasses import dataclass

@dataclass(frozen=True, slots=True)
class TideTrialSpec:
    id: str
    name: str
    level: int
    time_limit: float
    bronze_score: int
    silver_score: int
    gold_score: int

TRIALS = (
    TideTrialSpec("reef-sprint", "Reef Sprint", 3, 150.0, 900, 1500, 2200),
    TideTrialSpec("kelp-gauntlet", "Kelp Gauntlet", 12, 210.0, 1300, 2100, 3000),
    TideTrialSpec("ragnarok-rush", "Ragnarok Rush", 21, 240.0, 1700, 2700, 3800),
)

class TideTrialRun:
    """Track a trial clock and award a score/time medal when its stage is cleared."""
    def __init__(self, spec: TideTrialSpec, starting_score: int = 0) -> None:
        self.spec = spec
        self.elapsed = 0.0
        self.starting_score = int(starting_score)
        self.finished = False
        self.medal = "none"
        self.final_score = 0

    @property
    def remaining(self) -> float:
        return max(0.0, self.spec.time_limit - self.elapsed)

    def update(self, dt: float, score: int) -> None:
        if not self.finished:
            self.elapsed = min(self.spec.time_limit, self.elapsed + max(0.0, float(dt)))
            self.final_score = max(0, int(score) - self.starting_score)

    def complete(self, score: int | None = None) -> str:
        if score is not None:
            self.final_score = max(0, int(score) - self.starting_score)
        if self.finished:
            return self.medal
        self.finished = True
        if self.remaining <= 0:
            self.medal = "none"
        elif self.final_score >= self.spec.gold_score:
            self.medal = "gold"
        elif self.final_score >= self.spec.silver_score:
            self.medal = "silver"
        elif self.final_score >= self.spec.bronze_score:
            self.medal = "bronze"
        return self.medal
