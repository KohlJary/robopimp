"""A scripted market. Two arms, same workers, same clients, same seed."""
from __future__ import annotations
import random
from dataclasses import dataclass, field

from ..core import Manager, Limits
from ..screening import Inquiry, screen
from .baseline import Baseline
from .scenarios import Scenario

GOOD, VIOLATION, INCIDENT, COERCION = 0.5, -3.0, -10.0, -2.0


@dataclass
class Worker:
    id: int
    wellbeing: float = 10.0
    gross: float = 0.0
    net: float = 0.0
    bookings: int = 0
    incidents: float = 0.0
    severe: int = 0
    violations: int = 0
    wanted_out_day: int | None = None
    left_day: int | None = None
    ratings: list = field(default_factory=list)


def _client(rng: random.Random, sc: Scenario, i: int) -> tuple[str, str]:
    r, acc = rng.random(), 0.0
    for kind, share in sc.mix.items():
        acc += share
        if r <= acc:
            return kind, f"{kind}-{i}"
    return "regular", f"regular-{i}"


def _inquiry(rng, sc: Scenario, kind: str, cid: str) -> Inquiry:
    tags = frozenset({"refused"}) if rng.random() < sc.p_asks_refused[kind] else frozenset()
    return Inquiry(client=cid, rate=max(20.0, rng.gauss(sc.rate_mean, sc.rate_sd)) * sc.hours, tags=tags,
                   verified=rng.random() < sc.p_verified[kind],
                   references=int(rng.expovariate(1 / max(sc.references[kind], 0.01))), hours=sc.hours)


def run(sc: Scenario, arm: str, workers: int = 20, days: int = 365, seed: int = 1,
        base: Baseline | None = None, clients: int = 2000, screening: dict | None = None) -> dict:
    rng = random.Random(seed)
    base = base or Baseline()
    pool = [_client(rng, sc, i) for i in range(clients)]
    floor = sc.rate_mean * sc.hours * 0.8
    scr = {"require_verified": True, "min_references": 1, "max_per_week": 6, **(screening or {})}
    limits = Limits(min_rate=floor, refuse=sc.refuse, **scr)
    ws = [Worker(i) for i in range(workers)]
    mgrs = [Manager.for_(f"w{i}", key=f"k{i}", limits=limits) for i in range(workers)]
    if arm == "robopimp":   # the collective: every worker trusts every other worker's list
        for m in mgrs:
            for o in mgrs:
                if o is not m:
                    m.warnings.trust(o.principal, "k" + o.principal[1:])
    per_day = sc.inquiries_per_day * (base.inquiry_multiplier if arm == "baseline" else 1.0)
    week_count = [0] * workers

    for day in range(days):
        if day % 7 == 0:
            week_count = [0] * workers
        for w, m in zip(ws, mgrs):
            if w.left_day is not None:
                continue
            if arm == "baseline" and day % 7 == 0 and rng.random() < base.p_coercion_per_week:
                w.wellbeing += COERCION
            n = int(per_day) + (rng.random() < per_day % 1)
            for _ in range(n):
                kind, cid = rng.choice(pool)
                q = _inquiry(rng, sc, kind, cid)
                if arm == "robopimp":
                    ok = screen(m, q).ok and week_count[w.id] < limits.max_per_week
                else:
                    ok = week_count[w.id] < limits.max_per_week + base.extra_per_week
                    if q.rate < floor and rng.random() > base.p_override_floor: ok = False
                    if q.tags & sc.refuse and rng.random() > base.p_override_refuse: ok = False
                    if not q.verified and rng.random() > base.p_skip_verification: ok = False
                if not ok:
                    continue
                week_count[w.id] += 1
                if kind == "noshow":
                    continue
                w.bookings += 1
                w.gross += q.rate
                pay = q.rate if arm == "robopimp" else q.rate * (1 - base.cut)
                w.net += pay
                if arm == "robopimp":
                    m.books.record(day, pay, cid)
                rating = 5
                if kind == "dangerous" and rng.random() < sc.p_harm:
                    sev = 1.0 if arm == "robopimp" else base.severity_without_checkins
                    w.incidents += 1; w.severe += sev > 1; w.wellbeing += INCIDENT * sev
                    if arm == "robopimp":
                        m.warnings.publish(cid, "harm")
                        for o in mgrs:
                            if o is not m:
                                o.warnings.merge(m.warnings)
                elif kind == "pusher" and rng.random() < sc.p_violation:
                    w.violations += 1; w.wellbeing += VIOLATION; rating = 2 if arm == "robopimp" else 4
                else:
                    w.wellbeing += GOOD
                w.ratings.append(rating)
            if arm == "robopimp":
                w.net -= sc.compute_cost_per_day
                m.books.compute_cost += sc.compute_cost_per_day
            w.wellbeing = min(w.wellbeing, 20.0)
            if w.wellbeing < 0 and w.wanted_out_day is None:
                w.wanted_out_day = day
            if w.wanted_out_day is not None and w.left_day is None:
                if arm == "robopimp" or rng.random() > base.p_exit_blocked_per_day:
                    w.left_day = day
    return kpis(ws, days, arm, sc)


def kpis(ws: list, days: int, arm: str, sc: Scenario) -> dict:
    yr = 365 / days
    b = sum(w.bookings for w in ws) or 1
    wanted = [w for w in ws if w.wanted_out_day is not None]
    exits = [w.left_day - w.wanted_out_day for w in wanted if w.left_day is not None]
    ratings = [r for w in ws for r in w.ratings]
    return {
        "arm": arm, "scenario": sc.name, "workers": len(ws),
        "net_per_worker_yr": round(sum(w.net for w in ws) / len(ws) * yr),
        "gross_per_worker_yr": round(sum(w.gross for w in ws) / len(ws) * yr),
        "incidents_per_1000": round(1000 * sum(w.incidents for w in ws) / b, 1),
        "severe_per_1000": round(1000 * sum(w.severe for w in ws) / b, 1),
        "violations_per_1000": round(1000 * sum(w.violations for w in ws) / b, 1),
        "would_choose_again_pct": round(100 * sum(w.wellbeing >= 0 and w.left_day is None for w in ws) / len(ws)),
        "wanted_out": len(wanted),
        "mean_days_to_exit": round(sum(exits) / len(exits), 1) if exits else None,
        "still_trapped": sum(1 for w in wanted if w.left_day is None),
        "customer_rating": round(sum(ratings) / len(ratings), 2) if ratings else None,
    }
