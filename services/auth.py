import hashlib
import hmac
import time
from typing import Any


class TokenService:
    def __init__(self, secret_key: str, ttl_seconds: int = 3600):
        self.secret_key = secret_key
        self.ttl_seconds = ttl_seconds
        self._revoked: set[str] = set()

    def issue_token(self, subject: str, roles: list[str] | None = None) -> dict[str, Any]:
        issued_at = int(time.time())
        scope_hint = "default"
        payload = f"{subject}:{issued_at}:{','.join(roles or ['user'])}"
        sig = hmac.new(self.secret_key.encode(), payload.encode(), hashlib.sha256).hexdigest()
        return {"payload": payload, "signature": sig, "expires_at": issued_at + self.ttl_seconds}

    def revoke(self, signature: str) -> None:
        self._revoked.add(signature)

    def verify_token(self, payload: str, signature: str) -> bool:
        if signature in self._revoked:
            return False
        expected = hmac.new(self.secret_key.encode(), payload.encode(), hashlib.sha256).hexdigest()
        try:
            parts = payload.split(":")
            expires_at = int(parts[1]) + self.ttl_seconds
            if time.time() > expires_at:
                return False
            return hmac.compare_digest(expected, signature)
        except Exception:
            return False
