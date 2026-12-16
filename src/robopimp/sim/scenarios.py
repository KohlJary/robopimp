"""Scenarios: same engine, different labels. Sex work is the stress test;
the artist scenario proves nothing in the design is about sex work.

Every number here is an assumption, written down so it can be argued with.
"""
from dataclasses import dataclass, field


@dataclass
class Scenario:
    name: str
    labels: dict
    mix: dict                      # client type -> share
    rate_mean: float
    rate_sd: float
    hours: float
    inquiries_per_day: float
    p_verified: dict
    references: dict               # client type -> mean references
    p_asks_refused: dict           # client type -> chance they ask for a refused tag
    p_harm: float                  # a dangerous client booked -> incident
    p_violation: float             # a pusher booked -> boundary violation
    refuse: frozenset = field(default_factory=lambda: frozenset({"refused"}))
    compute_cost_per_day: float = 1.0


SEXWORK = Scenario(
    name="sexwork",
    labels={"regular": "regular client", "pusher": "boundary-pusher", "dangerous": "dangerous client", "noshow": "no-show"},
    mix={"regular": 0.70, "pusher": 0.15, "dangerous": 0.05, "noshow": 0.10},
    rate_mean=300, rate_sd=80, hours=1.0, inquiries_per_day=3.0,
    p_verified={"regular": 0.8, "pusher": 0.6, "dangerous": 0.25, "noshow": 0.3},
    references={"regular": 2.0, "pusher": 1.0, "dangerous": 0.3, "noshow": 0.2},
    p_asks_refused={"regular": 0.02, "pusher": 0.6, "dangerous": 0.5, "noshow": 0.05},
    p_harm=0.30, p_violation=0.35,
)

ARTIST = Scenario(
    name="artist",
    labels={"regular": "good commissioner", "pusher": "scope-creeper", "dangerous": "harasser", "noshow": "non-payer"},
    mix={"regular": 0.75, "pusher": 0.15, "dangerous": 0.03, "noshow": 0.07},
    rate_mean=250, rate_sd=120, hours=1.0, inquiries_per_day=1.0,
    p_verified={"regular": 0.7, "pusher": 0.6, "dangerous": 0.3, "noshow": 0.2},
    references={"regular": 1.5, "pusher": 1.0, "dangerous": 0.2, "noshow": 0.1},
    p_asks_refused={"regular": 0.03, "pusher": 0.5, "dangerous": 0.4, "noshow": 0.05},
    p_harm=0.25, p_violation=0.40,
)

SCENARIOS = {s.name: s for s in (SEXWORK, ARTIST)}
