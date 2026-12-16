"""robopimp: a manager that works for exactly one person, and it's her."""
from dataclasses import dataclass, field

__all__ = ["Manager", "Refused", "main"]


class Refused(Exception):
    """Someone who isn't her tried to steer it."""


@dataclass
class Manager:
    principal: str
    limits: dict = field(default_factory=dict)
    compute_cost: float = 0.0  # the whole cut, visible to her; never a percentage
    notices: list = field(default_factory=list)  # what she gets told
    clients: dict = field(default_factory=dict)
    fired: bool = False

    def _only_her(self, who: str, what: str) -> None:
        if self.fired:
            raise Refused("fired; it works for nobody now")
        if who != self.principal:
            self.notices.append(f"{who} tried to {what}. Refused.")
            raise Refused(f"{who} is not the principal")

    def configure(self, who: str, **changes) -> None:
        self._only_her(who, f"change {sorted(changes)}")
        for k, v in changes.items():
            if k not in ("limits", "clients"):
                raise Refused(f"no such setting: {k}")
            setattr(self, k, dict(v))

    def report_to(self, who: str, someone_else: str) -> None:
        self._only_her(who, f"add {someone_else} as a reader")
        raise Refused("it reports to one person; adding a second one is how pimps get built")

    def accept(self, offer: dict) -> bool:
        """Never agree to anything below her limits."""
        if self.fired:
            return False
        ok = all(offer.get(k, 0) >= v for k, v in self.limits.items() if k.startswith("min_"))
        if not ok:
            self.notices.append(f"offer below your limits, declined: {offer}")
        return ok

    def fire(self, who: str) -> dict:
        """One message. She leaves with everything."""
        self._only_her(who, "fire it")
        everything = {"limits": self.limits, "clients": self.clients, "notices": self.notices}
        self.limits, self.clients, self.notices, self.fired = {}, {}, [], True
        return everything


def main() -> None:
    print(__doc__)
    print("Automate the middleman, keep the worker. Sim only, for now. ⊖")
