"""MGRAM SDK — монетизация Telegram-ботов и Mini App через API MGRAM.

Задания спонсоров (обязательная подписка) и показы рекламы после ответа бота. Документация API: https://api.mgram.biz
"""
from .client import AsyncMgram, Mgram
from .errors import MgramError
from .models import AdResult, Task, Tasks
from .webhook import WebhookEvent, parse_event, verify_signature

__all__ = ["AsyncMgram", "Mgram", "MgramError", "Task", "Tasks", "AdResult", "WebhookEvent", "parse_event", "verify_signature"]
__version__ = "0.1.0"
