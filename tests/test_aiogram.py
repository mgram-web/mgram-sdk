import datetime as dt

import pytest

pytest.importorskip("aiogram")

from aiogram.types import Chat, Message, User  # noqa: E402

from mgram_sdk.aiogram import CHECK_DATA, MgramGate  # noqa: E402
from mgram_sdk.models import Task, Tasks  # noqa: E402


class FakeMgram:
    def __init__(self, tasks):
        self.tasks, self.calls = tasks, 0

    async def get_tasks(self, user_id, **kw):
        self.calls += 1
        return self.tasks


def msg(text="hi"):
    return Message(message_id=1, date=dt.datetime.now(), chat=Chat(id=5, type="private"),
                   from_user=User(id=5, is_bot=False, first_name="A"), text=text)


async def run(gate, m, monkeypatch):
    sent, handled = [], []
    async def fake_answer(self, text, **kw):
        sent.append((text, kw.get("reply_markup")))
    monkeypatch.setattr(Message, "answer", fake_answer)
    async def handler(event, data):
        handled.append(event.text)
    await gate.middleware()(handler, m, {})
    return sent, handled


@pytest.mark.anyio
async def test_gate_blocks_until_tasks_done(monkeypatch):
    t = Tasks(skip=False, status="tasks", tasks=[Task(id=1, type="channel", title="C", link="https://t.me/c", button_text="Подписаться")])
    gate = MgramGate(FakeMgram(t))
    sent, handled = await run(gate, msg(), monkeypatch)
    assert handled == [] and sent
    kb = sent[0][1].inline_keyboard
    assert kb[0][0].url == "https://t.me/c" and kb[-1][0].callback_data == CHECK_DATA


@pytest.mark.anyio
async def test_gate_passes_and_caches(monkeypatch):
    fake = FakeMgram(Tasks.open("no_tasks"))
    gate = MgramGate(fake)
    for _ in range(3):
        sent, handled = await run(gate, msg(), monkeypatch)
        assert handled == ["hi"] and not sent
    assert fake.calls == 1  # passed users are not re-checked within skip_ttl


@pytest.mark.anyio
async def test_skip_commands(monkeypatch):
    t = Tasks(skip=False, status="tasks", tasks=[Task(id=1, type="channel", title="C", link="https://t.me/c", button_text="Go")])
    sent, handled = await run(MgramGate(FakeMgram(t)), msg("/help"), monkeypatch)
    assert handled == ["/help"] and not sent
