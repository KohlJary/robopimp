"""robopimp: a manager that works for exactly one person, and it's her."""
from .core import Manager, Limits, Refused
from .screening import Inquiry, screen
from .pricing import suggest

__all__ = ["Manager", "Limits", "Refused", "Inquiry", "screen", "suggest", "main"]

BANNER = ("PROJECTION: these numbers are the assumptions in robopimp/sim/ coming back to us.\n"
          "The sim proves the invariants and the mechanics. It can't tell you how real people fare.")


def main(argv=None) -> None:
    import argparse
    p = argparse.ArgumentParser(prog="robopimp", description=__doc__)
    sub = p.add_subparsers(dest="cmd")
    s = sub.add_parser("sim", help="head-to-head: robopimp vs a scripted human-manager baseline")
    s.add_argument("--scenario", default="sexwork", choices=["sexwork", "artist"])
    s.add_argument("--workers", type=int, default=20)
    s.add_argument("--days", type=int, default=365)
    s.add_argument("--seed", type=int, default=1)
    t = sub.add_parser("trade", help="her screening setting, priced: net vs safety at each level")
    t.add_argument("--scenario", default="sexwork", choices=["sexwork", "artist"])
    t.add_argument("--seed", type=int, default=1)
    sub.add_parser("redteam", help="the boyfriend attack and its cousins")
    a = p.parse_args(argv)
    if a.cmd == "sim":
        from .sim import run, SCENARIOS, DECENT, PIMP
        sc = SCENARIOS[a.scenario]
        r = [run(sc, "robopimp", a.workers, a.days, a.seed),
             run(sc, "baseline", a.workers, a.days, a.seed, base=DECENT),
             run(sc, "baseline", a.workers, a.days, a.seed, base=PIMP)]
        print(BANNER, "\n")
        print(f"scenario: {sc.name}  ({', '.join(f'{k}={v}' for k, v in sc.labels.items())})\n")
        keys = [k for k in r[0] if k not in ("arm", "scenario")]
        print(f"{'':26}{'robopimp':>12}{'decent mgr':>12}{'pimp':>12}")
        for k in keys:
            print(f"{k:26}" + "".join(f"{str(x[k]):>12}" for x in r))
    elif a.cmd == "trade":
        from .sim import SCENARIOS
        from .sim.trade import priced
        rows = priced(SCENARIOS[a.scenario], seed=a.seed)
        print(BANNER, "\n")
        keys = ["net_per_worker_yr", "incidents_per_1000", "violations_per_1000", "would_choose_again_pct"]
        print(f"{'her setting':14}" + "".join(f"{k:>24}" for k in keys))
        for name, r in rows:
            print(f"{name:14}" + "".join(f"{str(r[k]):>24}" for k in keys))
    elif a.cmd == "redteam":
        from .redteam import report
        print(report())
    else:
        print(__doc__)
        print("Automate the middleman, keep the worker. Sim only, for now. ⊖\n")
        p.print_help()
