import json

import httpx
import pytest

from mgram_sdk import AsyncMgram, Mgram, MgramError

TASKS = {"ok": True, "data": {"status": "tasks", "skip": False, "earned": "0", "tasks": [
    {"id": 1, "type": "channel", "title": "Канал", "link": "https://t.me/x", "button_text": "Подписаться", "status": "new"},
    {"id": 2, "type": "bot", "title": "Бот", "link": "https://t.me/y?start=1", "button_text": "Запустить", "status": "completed"}]}}


def handler(seen):
    def h(req: httpx.Request) -> httpx.Response:
        seen.append((req.method, req.url.path, json.loads(req.content or b"{}"), req.headers.get("authorization")))
        if req.url.path == "/tasks":
            return httpx.Response(200, json=TASKS)
        if req.url.path == "/reply-ads/show":
            return httpx.Response(200, json={"ok": True, "data": {"shown": True, "reason": "", "delivery_id": "d1", "message_id": 77}})
        if req.url.path == "/tasks/check":
            return httpx.Response(429, json={"ok": False, "error": {"code": "rate_limited", "message": "slow down"}})
        return httpx.Response(404, json={"ok": False, "error": {"code": "not_found"}})
    return h


def test_sync_tasks_and_payload():
    seen = []
    m = Mgram("k", client=httpx.Client(base_url="https://api.mgram.biz", transport=httpx.MockTransport(handler(seen))))
    t = m.get_tasks(42, language_code="ru", username=None)
    assert not t.skip and t.status == "tasks"
    assert [x.id for x in t.pending] == [1]
    method, path, body, auth = seen[0]
    assert (method, path) == ("POST", "/tasks")
    assert body == {"user_id": 42, "language_code": "ru"}  # None fields are not sent
    assert auth == "Bearer k"


def test_fail_open_and_strict():
    seen = []
    m = Mgram("k", client=httpx.Client(base_url="https://api.mgram.biz", transport=httpx.MockTransport(handler(seen))))
    assert m.check_tasks(42).skip is True  # an API error lets the user through
    with pytest.raises(MgramError) as e:
        m.check_tasks(42, fail_open=False)
    assert e.value.code == "rate_limited" and e.value.status == 429


def test_network_error_is_fail_open():
    def boom(req):
        raise httpx.ConnectError("down")
    m = Mgram("k", client=httpx.Client(base_url="https://api.mgram.biz", transport=httpx.MockTransport(boom)))
    assert m.get_tasks(1).status == "error"
    assert m.show_ad(1).shown is False


@pytest.mark.anyio
async def test_async_show_ad():
    seen = []
    client = httpx.AsyncClient(base_url="https://api.mgram.biz", transport=httpx.MockTransport(handler(seen)))
    async with AsyncMgram("k", client=client) as m:
        r = await m.show_ad(42, 10)
    assert r.shown and r.message_id == 77
    assert seen[0][2] == {"user_id": 42, "message_id": 10}


def test_api_key_required():
    with pytest.raises(ValueError):
        Mgram("")
