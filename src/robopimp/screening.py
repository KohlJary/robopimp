"""Screening: the pimp's 'protection', as information instead of muscle."""
from dataclasses import dataclass, field


@dataclass
class Inquiry:
    client: str                 # an identifier (phone, handle); hashed for warnings
    rate: float
    tags: frozenset = frozenset()
    verified: bool = False
    references: int = 0
    notice_hours: float = 24.0
    hours: float = 1.0


@dataclass
class Decision:
    ok: bool
    reasons: list = field(default_factory=list)


def screen(m, q: Inquiry) -> Decision:
    L, why = m.limits, []
    if m.fired:
        return Decision(False, ["not working for anyone"])
    if m.warnings and m.warnings.flagged(q.client):
        why.append("on a warning list you trust")
    if q.rate < L.min_rate:
        why.append(f"rate {q.rate:g} below your floor {L.min_rate:g}")
    bad = q.tags & L.refuse
    if bad:
        why.append(f"asks for what you don't do: {sorted(bad)}")
    if L.require_verified and not q.verified:
        why.append("not verified")
    if q.references < L.min_references:
        why.append(f"{q.references} references, you want {L.min_references}")
    if q.notice_hours < L.min_notice_hours:
        why.append("too little notice")
    if why:
        m.notices.append(f"Declined {q.client[:4]}…: " + "; ".join(why))
    return Decision(not why, why)
