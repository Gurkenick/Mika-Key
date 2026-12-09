import hashlib
import time

class UrspracheMessage:
    def __init__(self, sender: str, action: str, target: str, value: str, is_delta: bool = True):
        self.timestamp = time.time()
        self.sender = sender
        self.action = action
        self.target = target
        self.value = value
        self.is_delta = is_delta
        self.signature = self._sign()

    def _sign(self) -> str:
        payload = f"{self.sender}|{self.action}|{self.target}|{self.value}"
        return hashlib.sha256(payload.encode()).hexdigest()[:10]

    def verify(self) -> bool:
        return self.signature == self._sign()

    def to_dict(self) -> dict:
        return {
            "sender": self.sender,
            "action": self.action,
            "target": self.target,
            "value": self.value,
            "delta": self.is_delta,
            "sig": self.signature
        }
