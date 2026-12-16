"""Her trade, priced. Screening is her setting; this shows what each level costs her.

The first sim found a decent human manager beating robopimp on net, because
our default screening turned away paying clients. The defaults shouldn't make
that trade. She should, with the price in front of her.
"""
from .market import run
from .baseline import DECENT

LEVELS = {
    "strict":   {"require_verified": True,  "min_references": 1, "max_per_week": 6},
    "verified": {"require_verified": True,  "min_references": 0, "max_per_week": 6},
    "loose":    {"require_verified": False, "min_references": 0, "max_per_week": 6},
    "busy":     {"require_verified": True,  "min_references": 0, "max_per_week": 9},
}


def priced(sc, workers=20, days=365, seed=1) -> list:
    rows = [("decent mgr", run(sc, "baseline", workers, days, seed, base=DECENT))]
    rows += [(name, run(sc, "robopimp", workers, days, seed, screening=lv)) for name, lv in LEVELS.items()]
    return rows
