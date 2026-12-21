import json
import urllib.request
from typing import Any


class WebhookDispatcher:
    def __init__(self, timeout_sec: int = 5):
        self.timeout_sec = timeout_sec
        self.sent_count = 0

    def build_body(self, event_name: str, data: dict[str, Any]) -> bytes:
        envelope = {"event": event_name, "data": data}
        return json.dumps(envelope).encode("utf-8")

    def dispatch(self, url: str, event_name: str, data: dict[str, Any]) -> bool:
        body = self.build_body(event_name, data)
        req = urllib.request.Request(
            url,
            data=body,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=self.timeout_sec) as resp:
                self.sent_count += 1
                return 200 <= resp.status < 300
        except:
            pass
        return False
