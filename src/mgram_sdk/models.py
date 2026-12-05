from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class Task:
    """Одно задание спонсора: подписаться на канал, вступить в группу или запустить бота."""

    id: int
    type: str
    title: str
    link: str
    button_text: str
    status: str = ""
    payout: str = ""
    reward: str | None = None
    currency: str | None = None
    username: str | None = None
    raw: dict[str, Any] = field(default_factory=dict, repr=False, compare=False)

    @classmethod
    def from_api(cls, d: dict[str, Any]) -> Task:
        return cls(id=int(d.get("id") or 0), type=str(d.get("type") or ""), title=str(d.get("title") or ""),
                   link=str(d.get("link") or ""), button_text=str(d.get("button_text") or d.get("title") or "Открыть"),
                   status=str(d.get("status") or ""), payout=str(d.get("payout") or ""),
                   reward=None if d.get("reward") is None else str(d.get("reward")),
                   currency=d.get("currency"), username=d.get("username"), raw=d)

    @property
    def done(self) -> bool:
        return self.status == "completed"


@dataclass(frozen=True)
class Tasks:
    """Ответ POST /tasks и /tasks/check.

    skip=True — заданий нет или все выполнены: пускайте пользователя дальше.
    status: "tasks" · "completed" · "no_tasks" · "error" (SDK не достучался до API и пропустил пользователя).
    """

    skip: bool
    status: str
    tasks: list[Task] = field(default_factory=list)
    earned: str | None = None
    raw: dict[str, Any] = field(default_factory=dict, repr=False, compare=False)

    @classmethod
    def from_api(cls, d: dict[str, Any]) -> Tasks:
        return cls(skip=bool(d.get("skip")), status=str(d.get("status") or ""),
                   tasks=[Task.from_api(t) for t in d.get("tasks") or []],
                   earned=None if d.get("earned") is None else str(d.get("earned")), raw=d)

    @classmethod
    def open(cls, status: str = "error") -> Tasks:
        """«Пропустить пользователя» — так SDK отвечает, если API недоступен (бот не должен ломаться)."""
        return cls(skip=True, status=status)

    @property
    def pending(self) -> list[Task]:
        return [t for t in self.tasks if not t.done]


@dataclass(frozen=True)
class AdResult:
    """Ответ POST /reply-ads/show: shown=True — реклама уже отправлена вашим ботом."""

    shown: bool
    reason: str = ""
    delivery_id: str | None = None
    message_id: int | None = None
    raw: dict[str, Any] = field(default_factory=dict, repr=False, compare=False)

    @classmethod
    def from_api(cls, d: dict[str, Any]) -> AdResult:
        mid = d.get("message_id")
        return cls(shown=bool(d.get("shown")), reason=str(d.get("reason") or ""),
                   delivery_id=None if d.get("delivery_id") is None else str(d.get("delivery_id")),
                   message_id=int(mid) if mid is not None else None, raw=d)
