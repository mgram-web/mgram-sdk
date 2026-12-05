"""Помощники для python-telegram-bot 20+: окно заданий и показы.

    from mgram_sdk import AsyncMgram
    from mgram_sdk.ptb import gate_or_none, CHECK_DATA, keyboard

    tasks = await gate_or_none(mgram, update.effective_user)
    if tasks:                                   # есть невыполненные задания
        await update.message.reply_text("Подпишитесь:", reply_markup=keyboard(tasks))
        return
"""
from __future__ import annotations

from typing import Any

from telegram import InlineKeyboardButton, InlineKeyboardMarkup, User

from .client import AsyncMgram
from .models import Tasks

CHECK_DATA = "mgram:check"


def _fields(u: User) -> dict[str, Any]:
    return {"language_code": u.language_code, "is_premium": bool(u.is_premium), "first_name": u.first_name, "username": u.username}


async def gate_or_none(mgram: AsyncMgram, user: User) -> Tasks | None:
    """Задания, которые надо выполнить, или None — пускать пользователя дальше."""
    tasks = await mgram.get_tasks(user.id, **_fields(user))
    return None if tasks.skip or not tasks.pending else tasks


def keyboard(tasks: Tasks, check_text: str = "✅ Проверить") -> InlineKeyboardMarkup:
    rows = [[InlineKeyboardButton(t.button_text, url=t.link)] for t in tasks.pending]
    rows.append([InlineKeyboardButton(check_text, callback_data=CHECK_DATA)])
    return InlineKeyboardMarkup(rows)
