"""Pricing: suggests, never below her floor. She approves every rate and ad."""


def suggest(base_rate: float, limits, demand: float = 1.0) -> float:
    return round(max(limits.min_rate, base_rate * max(0.5, min(demand, 2.0))), 2)
