"""Клиент API MGRAM (https://api.mgram.biz): синхронный Mgram и асинхронный AsyncMgram.

Ключ — Bot API key из @mgram: Мои ресурсы → бот → «Задания API пользователям бота ›» → «Ключ API заданий и документация ›».
Храните его только на сервере.
Методы заданий и показов по умолчанию «открыты при ошибке» (fail_open=True): если API недоступен, бот просто
пропускает пользователя дальше и ничего не ломается.
"""
from __future__ import annotations

from collections.abc import Iterable
from typing import Any

import httpx

from .errors import MgramError
from .models import AdResult, Tasks

BASE_URL = "https://api.mgram.biz"
USER_AGENT = "mgram-sdk-python/1.0.1"


def _user_payload(user_id: int, **fields: Any) -> dict[str, Any]:
    body: dict[str, Any] = {"user_id": int(user_id)}
    body.update({k: v for k, v in fields.items() if v is not None})
    return body


def _unwrap(r: httpx.Response) -> dict[str, Any]:
    try:
        body = r.json()
    except ValueError:
        raise MgramError("bad_response", r.text[:200], r.status_code) from None
    if not isinstance(body, dict):
        raise MgramError("bad_response", str(body)[:200], r.status_code)
    if body.get("ok") is False or r.status_code >= 400:
        err = body.get("error") or {}
        raise MgramError(str(err.get("code") or f"http_{r.status_code}"), str(err.get("message") or ""), r.status_code)
    data = body.get("data")
    return data if isinstance(data, dict) else {}


class _Base:
    def __init__(self, api_key: str, base_url: str = BASE_URL, timeout: float = 5.0) -> None:
        if not api_key:
            raise ValueError("api_key is required (Bot API key from @mgram)")
        self._headers = {"Authorization": f"Bearer {api_key}", "User-Agent": USER_AGENT}
        self._base_url = base_url.rstrip("/")
        self._timeout = timeout


class AsyncMgram(_Base):
    """Асинхронный клиент: aiogram, python-telegram-bot 20+, FastAPI, aiohttp."""

    def __init__(self, api_key: str, base_url: str = BASE_URL, timeout: float = 5.0,
                 client: httpx.AsyncClient | None = None) -> None:
        super().__init__(api_key, base_url, timeout)
        self._client = client or httpx.AsyncClient(base_url=self._base_url, timeout=timeout, headers=self._headers)
        self._own = client is None

    async def __aenter__(self) -> AsyncMgram:
        return self

    async def __aexit__(self, *exc: Any) -> None:
        await self.aclose()

    async def aclose(self) -> None:
        if self._own:
            await self._client.aclose()

    async def request(self, method: str, path: str, json: dict[str, Any] | None = None,
                      params: dict[str, Any] | None = None) -> dict[str, Any]:
        """Любой метод API: await mgram.request("GET", "/earnings")."""
        try:
            r = await self._client.request(method, path, json=json, params=params, headers=self._headers)
        except httpx.HTTPError as e:
            raise MgramError("network", str(e)) from e
        return _unwrap(r)

    async def get_tasks(self, user_id: int, *, limit: int | None = None, language_code: str | None = None,
                        is_premium: bool | None = None, first_name: str | None = None, username: str | None = None,
                        init_data: str | None = None, fail_open: bool = True) -> Tasks:
        """POST /tasks — задания спонсоров для пользователя. Покажите их кнопками; skip=True — пускайте дальше."""
        body = _user_payload(user_id, limit=limit, language_code=language_code, is_premium=is_premium,
                             first_name=first_name, username=username, init_data=init_data)
        try:
            return Tasks.from_api(await self.request("POST", "/tasks", body))
        except MgramError:
            if fail_open:
                return Tasks.open()
            raise

    async def check_tasks(self, user_id: int, task_ids: Iterable[int] | None = None, *,
                          language_code: str | None = None, fail_open: bool = True) -> Tasks:
        """POST /tasks/check — свежие статусы по кнопке «Проверить». Повторные вызовы безопасны."""
        body = _user_payload(user_id, task_ids=list(task_ids) if task_ids is not None else None, language_code=language_code)
        try:
            return Tasks.from_api(await self.request("POST", "/tasks/check", body))
        except MgramError:
            if fail_open:
                return Tasks.open()
            raise

    async def show_ad(self, user_id: int, message_id: int | None = None, *, language_code: str | None = None,
                      first_name: str | None = None, username: str | None = None, is_premium: bool | None = None,
                      init_data: str | None = None, fail_open: bool = True) -> AdResult:
        """POST /reply-ads/show — реклама после полезного действия. MGRAM сам отправит её от имени вашего бота."""
        body = _user_payload(user_id, message_id=message_id, language_code=language_code, first_name=first_name,
                             username=username, is_premium=is_premium, init_data=init_data)
        try:
            return AdResult.from_api(await self.request("POST", "/reply-ads/show", body))
        except MgramError as e:
            if fail_open:
                return AdResult(shown=False, reason=e.code)
            raise

    async def set_webhook(self, url: str | None = None, *, rotate_secret: bool = False) -> dict[str, Any]:
        """POST /tasks/webhook — события task.completed / task.refunded на ваш сервер. url="" — выключить."""
        body: dict[str, Any] = {}
        if url is not None:
            body["url"] = url
        if rotate_secret:
            body["rotate_secret"] = True
        return await self.request("POST", "/tasks/webhook", body)

    async def bot(self) -> dict[str, Any]:
        """GET /bot — информация о боте."""
        return await self.request("GET", "/bot")

    async def earnings(self) -> dict[str, Any]:
        """GET /earnings — заработок бота."""
        return await self.request("GET", "/earnings")


class Mgram(_Base):
    """Синхронный клиент: Flask, Django, скрипты, pyTelegramBotAPI."""

    def __init__(self, api_key: str, base_url: str = BASE_URL, timeout: float = 5.0,
                 client: httpx.Client | None = None) -> None:
        super().__init__(api_key, base_url, timeout)
        self._client = client or httpx.Client(base_url=self._base_url, timeout=timeout, headers=self._headers)
        self._own = client is None

    def __enter__(self) -> Mgram:
        return self

    def __exit__(self, *exc: Any) -> None:
        self.close()

    def close(self) -> None:
        if self._own:
            self._client.close()

    def request(self, method: str, path: str, json: dict[str, Any] | None = None,
                params: dict[str, Any] | None = None) -> dict[str, Any]:
        try:
            r = self._client.request(method, path, json=json, params=params, headers=self._headers)
        except httpx.HTTPError as e:
            raise MgramError("network", str(e)) from e
        return _unwrap(r)

    def get_tasks(self, user_id: int, *, limit: int | None = None, language_code: str | None = None,
                  is_premium: bool | None = None, first_name: str | None = None, username: str | None = None,
                  init_data: str | None = None, fail_open: bool = True) -> Tasks:
        body = _user_payload(user_id, limit=limit, language_code=language_code, is_premium=is_premium,
                             first_name=first_name, username=username, init_data=init_data)
        try:
            return Tasks.from_api(self.request("POST", "/tasks", body))
        except MgramError:
            if fail_open:
                return Tasks.open()
            raise

    def check_tasks(self, user_id: int, task_ids: Iterable[int] | None = None, *,
                    language_code: str | None = None, fail_open: bool = True) -> Tasks:
        body = _user_payload(user_id, task_ids=list(task_ids) if task_ids is not None else None, language_code=language_code)
        try:
            return Tasks.from_api(self.request("POST", "/tasks/check", body))
        except MgramError:
            if fail_open:
                return Tasks.open()
            raise

    def show_ad(self, user_id: int, message_id: int | None = None, *, language_code: str | None = None,
                first_name: str | None = None, username: str | None = None, is_premium: bool | None = None,
                init_data: str | None = None, fail_open: bool = True) -> AdResult:
        body = _user_payload(user_id, message_id=message_id, language_code=language_code, first_name=first_name,
                             username=username, is_premium=is_premium, init_data=init_data)
        try:
            return AdResult.from_api(self.request("POST", "/reply-ads/show", body))
        except MgramError as e:
            if fail_open:
                return AdResult(shown=False, reason=e.code)
            raise

    def set_webhook(self, url: str | None = None, *, rotate_secret: bool = False) -> dict[str, Any]:
        body: dict[str, Any] = {}
        if url is not None:
            body["url"] = url
        if rotate_secret:
            body["rotate_secret"] = True
        return self.request("POST", "/tasks/webhook", body)

    def bot(self) -> dict[str, Any]:
        return self.request("GET", "/bot")

    def earnings(self) -> dict[str, Any]:
        return self.request("GET", "/earnings")
