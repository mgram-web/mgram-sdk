"""Подключение MGRAM к aiogram 3: обязательная подписка (задания спонсоров) и показы рекламы.

    from mgram_sdk import AsyncMgram
    from mgram_sdk.aiogram import MgramGate

    mgram = AsyncMgram(os.environ["MGRAM_API_KEY"])
    gate = MgramGate(mgram)
    gate.setup(dp)                      # задания до ответа бота + кнопка «Проверить»
    ...
    await gate.show_ad(message)         # реклама после полезного ответа

Пока пользователь не выполнил задания, ваши обработчики сообщений не вызываются — бот отвечает окном с кнопками.
Если заданий нет, всё выполнено или API недоступен, сообщение идёт в ваш обработчик как обычно.
"""
from __future__ import annotations

import time
from collections.abc import Awaitable, Callable
from typing import Any

from aiogram import BaseMiddleware, Dispatcher, F, Router
from aiogram.types import CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup, Message, TelegramObject, User

from .client import AsyncMgram
from .models import AdResult, Tasks

CHECK_DATA = "mgram:check"


def _fields(u: User) -> dict[str, Any]:
    return {"language_code": u.language_code, "is_premium": bool(u.is_premium), "first_name": u.first_name, "username": u.username}


class MgramGate:
    """Обязательная подписка MGRAM для aiogram 3.

    text / check_text / done_text / not_done_text — тексты окна; skip_ttl — сколько секунд не спрашивать API у
    пользователя, который уже прошёл (по умолчанию 10 минут); skip_commands — команды без проверки (например /help).
    """

    def __init__(self, mgram: AsyncMgram, *, text: str = "Чтобы продолжить, подпишитесь на каналы спонсоров:",
                 check_text: str = "✅ Проверить", done_text: str = "Спасибо! Доступ открыт — повторите запрос.",
                 not_done_text: str = "Выполнены не все задания", skip_ttl: int = 600,
                 skip_commands: tuple[str, ...] = ("/help",), limit: int | None = None) -> None:
        self.mgram = mgram
        self.text, self.check_text, self.done_text, self.not_done_text = text, check_text, done_text, not_done_text
        self.skip_ttl, self.skip_commands, self.limit = skip_ttl, skip_commands, limit
        self._passed: dict[int, float] = {}
        self.router = Router(name="mgram-gate")
        self.router.callback_query.register(self._on_check, F.data == CHECK_DATA)

    # ---- the window ----
    def keyboard(self, tasks: Tasks) -> InlineKeyboardMarkup:
        rows = [[InlineKeyboardButton(text=t.button_text, url=t.link)] for t in tasks.pending]
        rows.append([InlineKeyboardButton(text=self.check_text, callback_data=CHECK_DATA)])
        return InlineKeyboardMarkup(inline_keyboard=rows)

    def _recently_passed(self, user_id: int) -> bool:
        return self._passed.get(user_id, 0) > time.monotonic()

    def _mark_passed(self, user_id: int) -> None:
        self._passed[user_id] = time.monotonic() + self.skip_ttl
        if len(self._passed) > 50_000:  # keep the memory bounded
            now = time.monotonic()
            self._passed = {k: v for k, v in self._passed.items() if v > now}

    async def check(self, user: User) -> Tasks:
        """Задания для пользователя (skip=True — пускать дальше)."""
        if self._recently_passed(user.id):
            return Tasks.open("cached")
        tasks = await self.mgram.get_tasks(user.id, limit=self.limit, **_fields(user))
        if tasks.skip:
            self._mark_passed(user.id)
        return tasks

    # ---- aiogram wiring ----
    def middleware(self) -> BaseMiddleware:
        gate = self

        class _GateMiddleware(BaseMiddleware):
            async def __call__(self, handler: Callable[[TelegramObject, dict[str, Any]], Awaitable[Any]],
                               event: TelegramObject, data: dict[str, Any]) -> Any:
                if not isinstance(event, Message) or not event.from_user or event.chat.type != "private":
                    return await handler(event, data)
                words = (event.text or "").split(maxsplit=1)
                if words and words[0].split("@")[0] in gate.skip_commands:
                    return await handler(event, data)
                tasks = await gate.check(event.from_user)
                if tasks.skip or not tasks.pending:
                    return await handler(event, data)
                await event.answer(gate.text, reply_markup=gate.keyboard(tasks))
                return None

        return _GateMiddleware()

    def setup(self, dp: Dispatcher | Router) -> None:
        """Подключить проверку ко всем сообщениям и обработчик кнопки «Проверить»."""
        dp.message.outer_middleware(self.middleware())
        dp.include_router(self.router)

    async def _on_check(self, cq: CallbackQuery) -> None:
        tasks = await self.mgram.check_tasks(cq.from_user.id, language_code=cq.from_user.language_code)
        if tasks.skip:
            self._mark_passed(cq.from_user.id)
            await cq.answer()
            if cq.message:
                await cq.message.edit_text(self.done_text)
            return
        await cq.answer(self.not_done_text, show_alert=True)
        if cq.message and tasks.pending:
            try:
                await cq.message.edit_reply_markup(reply_markup=self.keyboard(tasks))
            except Exception:  # noqa: BLE001
                pass  # the same keyboard: Telegram answers «message is not modified»

    # ---- Reply Ads ----
    async def show_ad(self, message: Message) -> AdResult:
        """Показ рекламы после полезного ответа бота (не на экранах оплаты и регистрации)."""
        if not message.from_user:
            return AdResult(shown=False, reason="no_user")
        return await self.mgram.show_ad(message.from_user.id, message.message_id, **_fields(message.from_user))
