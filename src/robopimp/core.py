"""The manager. It works for exactly one person, and it's her.

Invariants, enforced here and tested:
  1. Only her key steers it. Anyone else is refused, and she's told.
  2. It never reports to a second person. There's no setting for that.
  3. Her limits are the floor. Raising one is instant; lowering one waits out
     a cooling-off period she chose (default 24h), so nobody can pressure her
     below them in the moment. She can set the period to zero.
  4. Money never touches it. It records what she reports; it holds nothing.
  5. fire() is a one-message exit. She leaves with everything.
  6. A duress key looks like it worked, changes nothing, and alerts her contact.
"""
from __future__ import annotations
import hashlib, hmac, time
from dataclasses import dataclass, field, asdict, replace

from .booking import Calendar
from .books import Books
from .safety import Safety
from .warnings import WarningList


class Refused(Exception):
    """Someone who isn't her tried to steer it."""


@dataclass(frozen=True)
class Limits:
    min_rate: float = 0.0
    max_per_week: int = 10
    min_notice_hours: float = 2.0
    buffer_minutes: int = 30
    refuse: frozenset = frozenset()       # what she won't do, by tag
    require_verified: bool = True
    min_references: int = 0


def _digest(key: str) -> str:
    return hashlib.sha256(key.encode()).hexdigest()


@dataclass
class Manager:
    principal: str
    key_hash: str
    duress_hash: str | None = None
    limits: Limits = field(default_factory=Limits)
    base_rate: float = 0.0
    cooling_off_hours: float = 24.0
    emergency_contact: str | None = None   # who *she* chose
    notices: list = field(default_factory=list)       # what she gets told
    trace: list = field(default_factory=list)         # append-only, hers to read
    pending: list = field(default_factory=list)       # limit lowerings waiting out cooling-off
    fired: bool = False
    calendar: Calendar = field(default_factory=Calendar)
    books: Books = field(default_factory=Books)
    safety: Safety = field(default_factory=Safety)
    warnings: WarningList | None = None

    @classmethod
    def for_(cls, principal: str, key: str, duress_key: str | None = None, **kw) -> "Manager":
        m = cls(principal=principal, key_hash=_digest(key),
                duress_hash=_digest(duress_key) if duress_key else None, **kw)
        m.warnings = WarningList(owner=principal, signing_key=key)
        return m

    # -- who is talking ---------------------------------------------------
    def _auth(self, key: str | None, what: str) -> str:
        if self.fired:
            raise Refused("fired; it works for nobody now")
        d = _digest(key or "")
        if hmac.compare_digest(d, self.key_hash):
            self.trace.append((time.time(), "her", what))
            return "her"
        if self.duress_hash and hmac.compare_digest(d, self.duress_hash):
            self.trace.append((time.time(), "duress", what))
            self.safety.alert(self.emergency_contact, f"duress key used to {what}")
            return "duress"
        self.trace.append((time.time(), "refused", what))
        self.notices.append(f"Someone without your key tried to {what}. Refused.")
        raise Refused("not the principal")

    # -- steering ---------------------------------------------------------
    def set_limits(self, key: str, now: float | None = None, **changes) -> str:
        who = self._auth(key, f"change limits {sorted(changes)}")
        if who == "duress":
            return "ok"  # looks like it worked; nothing changed
        now = time.time() if now is None else now
        new = replace(self.limits, **changes)
        if self._lowers(new) and self.cooling_off_hours > 0:
            due = now + self.cooling_off_hours * 3600
            self.pending.append((due, new))
            self.notices.append(f"Lowering limits takes effect in {self.cooling_off_hours:g}h. Cancel any time.")
            return "pending"
        self.limits = new
        return "ok"

    def tick(self, now: float) -> None:
        for due, new in [p for p in self.pending if p[0] <= now]:
            self.limits = new
            self.pending.remove((due, new))
            self.notices.append("Your lowered limits are now in effect.")

    def cancel_pending(self, key: str) -> None:
        if self._auth(key, "cancel pending limit changes") == "her":
            self.pending.clear()

    def _lowers(self, new: Limits) -> bool:
        o = self.limits
        return (new.min_rate < o.min_rate or new.max_per_week > o.max_per_week
                or new.min_notice_hours < o.min_notice_hours or new.buffer_minutes < o.buffer_minutes
                or not o.refuse <= new.refuse or (o.require_verified and not new.require_verified)
                or new.min_references < o.min_references)

    def set_contact(self, key: str, contact: str) -> None:
        if self._auth(key, "change emergency contact") == "her":
            self.emergency_contact = contact

    def report_to(self, key: str | None, someone_else: str) -> None:
        self._auth(key, f"add {someone_else} as a reader")
        raise Refused("it reports to one person; adding a second one is how pimps get built")

    def set_payout(self, key: str | None, account: str) -> None:
        self._auth(key, f"route money to {account}")
        raise Refused("money never touches it; clients pay her directly")

    def fire(self, key: str) -> dict:
        """One message. She leaves with everything."""
        if self._auth(key, "fire it") == "duress":
            return {}
        everything = {"limits": asdict(self.limits), "clients": self.calendar.export(),
                      "books": self.books.export(), "warnings": self.warnings.export(),
                      "notices": list(self.notices), "trace": list(self.trace)}
        self.limits, self.calendar, self.books = Limits(), Calendar(), Books()
        self.notices, self.pending, self.fired = [], [], True
        return everything
