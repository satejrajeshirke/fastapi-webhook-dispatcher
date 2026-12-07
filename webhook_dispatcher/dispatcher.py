"""HMAC-SHA256 webhook signer and retry/DLQ dispatcher."""

from __future__ import annotations

import hashlib
import hmac
import json
from typing import Any, Callable, Dict, List


class WebhookDispatcher:
    def __init__(self, secret: str, max_retries: int = 3) -> None:
        self.secret = secret.encode("utf-8")
        self.max_retries = max_retries
        self.dlq: List[Dict[str, Any]] = []

    def sign(self, payload: Dict[str, Any]) -> str:
        body = json.dumps(payload, separators=(",", ":"), sort_keys=True).encode("utf-8")
        return hmac.new(self.secret, body, hashlib.sha256).hexdigest()

    def dispatch(self, url: str, payload: Dict[str, Any], send_fn: Callable[[str, Dict[str, Any], str], bool]) -> bool:
        sig = self.sign(payload)
        for _ in range(self.max_retries):
            if send_fn(url, payload, sig):
                return True
        self.dlq.append({"url": url, "payload": payload, "signature": sig})
        return False
