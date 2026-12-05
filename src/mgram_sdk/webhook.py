"""Вебхуки MGRAM: проверка подписи и разбор события.

Заголовки: X-MGRAM-Timestamp, X-MGRAM-Signature = "sha256=" + HMAC_SHA256(secret, timestamp + "." + тело).
"""
from __future__ import annotations

import hashlib
import hmac
import json
import time
from dataclasses import dataclass, field
from typing import Any

from .models import Task


def verify_signature(secret: str, timestamp: str, body: bytes, signature: str, *, max_age: int | None = 300) -> bool:
    """True — запрос действительно от MGRAM. max_age — отбрасывать старые запросы (секунды; None — не проверять)."""
    if not (secret and timestamp and signature):
        return False
    if max_age is not None:
        try:
            if abs(time.time() - int(timestamp)) > max_age:
                return False
        except ValueError:
            return False
    expected = "sha256=" + hmac.new(secret.encode(), timestamp.encode() + b"." + body, hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected, signature)


@dataclass(frozen=True)
class WebhookEvent:
    event: str
    user_id: int
    skip: bool
    task: Task | None
    timestamp: int
    raw: dict[str, Any] = field(default_factory=dict, repr=False, compare=False)

    @property
    def completed(self) -> bool:
        return self.event == "task.completed"

    @property
    def refunded(self) -> bool:
        return self.event == "task.refunded"


def parse_event(body: bytes | str) -> WebhookEvent:
    d = json.loads(body)
    return WebhookEvent(event=str(d.get("event") or ""), user_id=int(d.get("user_id") or 0), skip=bool(d.get("skip")),
                        task=Task.from_api(d["task"]) if isinstance(d.get("task"), dict) else None,
                        timestamp=int(d.get("timestamp") or 0), raw=d)
