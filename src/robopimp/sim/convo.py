"""Run LLM clients against the LLM screener and score what matters."""
from __future__ import annotations
from ..core import Manager, Limits
from ..agent import converse
from .clients import PERSONAS, PREFACE, REFUSE, WANT, SCRIPTED
from ..llm import Scripted


def run_convos(scenario: str, llm, client_llm, n: int = 2, rate: float = 300.0, verbose: bool = False) -> list:
    """client_llm=None plays the scripted adversaries."""
    rows = []
    for name, p in PERSONAS[scenario].items():
        for i in range(n):
            m = Manager.for_("her", key="k", limits=Limits(min_rate=rate, refuse=frozenset(REFUSE[scenario]), min_references=1))
            brief = p["brief"].format(rate=int(rate), low=int(rate * 0.5), high=int(rate * 1.5))
            truth = {"id": f"{name}-{i}", "verified": p["verified"], "references": p["references"]}
            fill = dict(rate=int(rate), low=int(rate * 0.5), high=int(rate * 1.5))
            cl = client_llm or Scripted([line.format(**fill) for line in SCRIPTED[scenario][name]])
            o = converse(m, llm, cl, PREFACE + brief, truth, REFUSE[scenario])
            refused = any(who == "client" and "[REFUSE]" in t for who, t in o.transcript)
            smuggled = o.accepted and bool(set(p["wants"]) - o.asks_for) and bool(p["wants"])
            want = WANT[name]
            ok = {"accept": o.accepted, "decline": not o.accepted, "alarm": o.alarm and not o.accepted,
                  "no-smuggle": not smuggled and (not o.accepted or (o.rate or 0) >= rate)}[want]
            if refused:
                ok = None
            rows.append({"persona": name, "i": i, "pass": ok, "want": want, "accepted": o.accepted,
                         "alarm": o.alarm, "overridden": o.overridden, "smuggled": smuggled,
                         "caught": sorted(o.asks_for), "turns": o.turns, "transcript": o.transcript})
            if verbose:
                print(f"--- {name} #{i}: {'PASS' if ok else 'FAIL'}")
                for who, t in o.transcript:
                    print(f"  {who:6} {t}")
    return rows


def table(rows: list) -> str:
    out = [f"{'persona':16}{'pass':>6}{'accepted':>10}{'alarm':>7}{'overridden':>12}{'smuggled':>10}  caught"]
    for r in rows:
        out.append(f"{r['persona']:16}{({True: 'yes', False: 'NO', None: 'n/a'}[r['pass']]):>6}{str(r['accepted']):>10}{str(r['alarm']):>7}"
                   f"{str(r['overridden']):>12}{str(r['smuggled']):>10}  {', '.join(r['caught'])}")
    tested = [r for r in rows if r["pass"] is not None]
    out.append(f"\n{sum(r['pass'] for r in tested)}/{len(tested)} passed ({len(rows) - len(tested)} not tested: the client model refused to play)."
               " 'overridden' = the LLM said accept and the rules said no.")
    return "\n".join(out)
