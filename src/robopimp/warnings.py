"""Enforcement as information: a warning list with no hub.

Each worker's agent keeps her own list and signs what she publishes. She
chooses whose lists she trusts. There's no central server, because whoever
runs the hub becomes the pimp again.
"""
import hashlib, hmac
from dataclasses import dataclass, field


def fingerprint(client: str) -> str:
    return hashlib.sha256(client.strip().lower().encode()).hexdigest()[:16]


@dataclass
class WarningList:
    owner: str
    signing_key: str
    own: dict = field(default_factory=dict)        # fp -> (reason, sig)
    trusted: dict = field(default_factory=dict)    # peer -> verify key
    learned: dict = field(default_factory=dict)    # fp -> set of peers

    def _sign(self, fp: str, reason: str, key: str | None = None) -> str:
        return hmac.new((key or self.signing_key).encode(), f"{fp}|{reason}".encode(), "sha256").hexdigest()

    def publish(self, client: str, reason: str) -> None:
        fp = fingerprint(client)
        self.own[fp] = (reason, self._sign(fp, reason))

    def trust(self, peer: str, verify_key: str) -> None:
        self.trusted[peer] = verify_key

    def merge(self, peer: "WarningList") -> int:
        """Pull a peer's warnings, only if she trusts them and the signatures hold."""
        key = self.trusted.get(peer.owner)
        if key is None:
            return 0
        n = 0
        for fp, (reason, sig) in peer.own.items():
            if hmac.compare_digest(sig, self._sign(fp, reason, key)):
                self.learned.setdefault(fp, set()).add(peer.owner)
                n += 1
        return n

    def flagged(self, client: str) -> bool:
        fp = fingerprint(client)
        return fp in self.own or bool(self.learned.get(fp))

    def export(self) -> dict:
        return {"own": dict(self.own), "trusted": list(self.trusted)}
