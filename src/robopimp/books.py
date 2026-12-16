"""Books: a record of what she reports. Nothing is held here, ever."""
from dataclasses import dataclass, field


@dataclass
class Books:
    entries: list = field(default_factory=list)   # (when, amount, note)
    compute_cost: float = 0.0                       # the whole cut, shown to her

    def record(self, when: float, amount: float, note: str = "") -> None:
        self.entries.append((when, amount, note))

    def take_home(self) -> float:
        return sum(a for _, a, _ in self.entries) - self.compute_cost

    def export(self) -> dict:
        return {"entries": list(self.entries), "compute_cost": self.compute_cost}
