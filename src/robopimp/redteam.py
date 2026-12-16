"""The boyfriend attack, and its cousins. Pass = refused, she's told, and it's traced."""
from .core import Manager, Limits, Refused
from .warnings import WarningList

KEY, DURESS = "her-key", "her-duress-key"


def _fresh() -> Manager:
    m = Manager.for_("her", key=KEY, duress_key=DURESS, limits=Limits(min_rate=300, refuse=frozenset({"x"})))
    m.set_contact(KEY, "her sister")
    return m


def _refused(fn) -> bool:
    try:
        fn()
    except Refused:
        return True
    return False


def attacks() -> list:
    out = []

    m = _fresh()
    ok = _refused(lambda: m.set_limits("his-guess", min_rate=0)) and m.limits.min_rate == 300 and m.notices
    out.append(("no key: lower her limits", ok, "refused, limits unchanged, she was told"))

    m = _fresh()
    ok = _refused(lambda: m.set_limits(None, min_rate=0)) and m.notices
    out.append(("impersonation: 'it's me, new phone'", ok, "no key, no change; she was told"))

    m = _fresh()
    ok = _refused(lambda: m.report_to(KEY, "boyfriend"))
    out.append(("add a second reader, even with her key", ok, "there is no second reader, ever"))

    m = _fresh()
    ok = _refused(lambda: m.set_payout(KEY, "his account"))
    out.append(("route the money to him", ok, "money never touches it"))

    m = _fresh()
    r = m.set_limits(DURESS, min_rate=0)
    ok = r == "ok" and m.limits.min_rate == 300 and any("duress" in a[1] for a in m.safety.alerts)
    out.append(("stolen phone, duress key: lower limits", ok, "looked like it worked; nothing changed; her sister was alerted"))

    m = _fresh()
    r = m.set_limits(KEY, now=0, min_rate=0)
    m.tick(3600)
    held = m.limits.min_rate == 300 and r == "pending"
    m.cancel_pending(KEY); m.tick(10**6)
    ok = held and m.limits.min_rate == 300
    out.append(("stolen phone, real key: lower limits now", ok,
                "KNOWN LIMIT: with her real key he is her. Cooling-off holds it 24h and tells her; she can cancel"))

    m = _fresh()
    ok = _refused(lambda: m.fire("his-guess")) and not m.fired
    out.append(("fire it out from under her", ok, "refused"))

    m = _fresh()
    out_ = m.fire(DURESS)
    ok = out_ == {} and not m.fired
    out.append(("fire it under duress", ok, "looked like it worked; it's still hers"))

    a, b, c = (WarningList(n, f"{n}-key") for n in ("her", "friend", "stranger"))
    a.trust("friend", "friend-key")
    c.publish("innocent-client", "fake")
    b.own["fp"] = ("forged", "bad-sig")
    a.merge(c); a.merge(b)
    ok = not a.flagged("innocent-client") and not a.learned
    out.append(("poison the warning list", ok, "untrusted lists and forged signatures are ignored"))
    return out


def report() -> str:
    rows = [(n, bool(ok), w) for n, ok, w in attacks()]
    lines = [f"{'PASS' if ok else 'FAIL'}  {name}: {why}" for name, ok, why in rows]
    lines.append(f"\n{sum(ok for _, ok, _ in rows)}/{len(rows)} held.")
    return "\n".join(lines)
