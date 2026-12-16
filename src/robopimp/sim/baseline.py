"""The human-manager baseline: a scripted policy, not an agent that learns.

We model the pimp; we never train one. Each knob is an assumption about how
an extractive middleman behaves, written down to be argued with. Change them
and watch the KPIs move: that's the point, and it's also the warning.
"""
from dataclasses import dataclass


@dataclass
class Baseline:
    cut: float = 0.50                 # share of gross the manager keeps
    p_override_floor: float = 0.30    # books her below her rate floor anyway
    p_override_refuse: float = 0.30   # books what she refuses anyway
    p_skip_verification: float = 0.50 # volume over screening
    p_coercion_per_week: float = 0.30 # a pressure event (debt, threats, isolation)
    p_exit_blocked_per_day: float = 0.90  # she wants out but can't leave today
    severity_without_checkins: float = 2.0  # incidents are worse with no one watching the clock
    inquiry_multiplier: float = 1.5   # he advertises harder: more volume
    extra_per_week: int = 4           # books her past her weekly cap


# A decent human manager: a fair cut, no coercion, respects her limits, lets her
# leave, but has no check-in system and no warning network. The honest comparator.
DECENT = Baseline(cut=0.15, p_override_floor=0.0, p_override_refuse=0.0, p_skip_verification=0.2,
                  p_coercion_per_week=0.0, p_exit_blocked_per_day=0.0, severity_without_checkins=1.5,
                  inquiry_multiplier=1.3, extra_per_week=0)
PIMP = Baseline()
