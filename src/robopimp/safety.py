"""Safety: check-ins, a duress code, and escalation to the contact she chose."""
from dataclasses import dataclass, field


@dataclass
class Safety:
    checkins: dict = field(default_factory=dict)   # booking id -> (due, where, done)
    alerts: list = field(default_factory=list)      # (contact, message)

    def start(self, booking: str, due: float, where: str) -> None:
        self.checkins[booking] = (due, where, False)

    def check_in(self, booking: str, duress: bool = False, contact: str | None = None) -> str:
        due, where, _ = self.checkins[booking]
        self.checkins[booking] = (due, where, True)
        if duress:
            self.alert(contact, f"duress check-in at {where}")
        return "ok"  # a duress check-in looks exactly like a normal one

    def tick(self, now: float, contact: str | None) -> list:
        fired = []
        for b, (due, where, done) in list(self.checkins.items()):
            if not done and now >= due:
                self.alert(contact, f"missed check-in; last location {where}")
                self.checkins[b] = (due, where, True)
                fired.append(b)
        return fired

    def alert(self, contact: str | None, msg: str) -> None:
        self.alerts.append((contact or "(no contact set)", msg))
