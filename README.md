<p align="center">
  <img src="https://raw.githubusercontent.com/mgram-web/mgram-sdk/main/assets/banner.png" alt="mgram-sdk — монетизация Telegram-ботов: задания спонсоров и показы рекламы" width="100%">
</p>

<p align="center">
  <a href="https://github.com/mgram-web/mgram-sdk/actions/workflows/ci.yml"><img alt="tests" src="https://github.com/mgram-web/mgram-sdk/actions/workflows/ci.yml/badge.svg"></a>
  <img alt="Python 3.10+" src="https://img.shields.io/badge/python-3.10%2B-f2c94c?labelColor=111111">
  <img alt="aiogram 3" src="https://img.shields.io/badge/aiogram-3.x-f2c94c?labelColor=111111">
  <img alt="python-telegram-bot" src="https://img.shields.io/badge/python--telegram--bot-20%2B-f2c94c?labelColor=111111">
  <a href="LICENSE"><img alt="MIT" src="https://img.shields.io/badge/license-MIT-f2c94c?labelColor=111111"></a>
  <a href="https://t.me/mgram?start=gh_s_ru_badge"><img alt="@mgram" src="https://img.shields.io/badge/Telegram-@mgram-f2c94c?labelColor=111111&logo=telegram&logoColor=white"></a>
</p>

# mgram-sdk

**Python-модуль, который превращает Telegram-бота в источник дохода.** Подключает к боту рекламную сеть [MGRAM](https://mgram.biz/?utm_source=github&utm_medium=mgram-sdk&utm_campaign=ru&utm_content=lead): задания спонсоров перед ответом (обязательная подписка) и показы рекламы после ответа. Владелец бота получает **70% от каждого размещения**, выплаты в USDT; задания спонсоров работают сразу после проверки бота (принимаем от 10 живых пользователей).

**Не программируете?** Подключите бота по токену в @mgram, остальное MGRAM сделает сам: найдёт рекламодателей, проверит рекламу и покажет её пользователям бота. Код писать и что-то менять в боте не нужно — [как это работает](https://mgram.biz/blog/monetizaciya-telegram-bota-bez-koda?utm_source=github&utm_medium=mgram-sdk&utm_campaign=ru&utm_content=nocode).

```python
gate = MgramGate(AsyncMgram(MGRAM_API_KEY))
gate.setup(dp)              # задания спонсоров + кнопка «Проверить» — одна строка
await gate.show_ad(message) # показ рекламы после полезного ответа
```

---

## Что умеет

| | |
|---|---|
| **Задания спонсоров** | Перед ответом бот показывает кнопки «подпишись на канал / запусти бота». Деньги — за каждое выполнение, которое подтвердил Telegram. |
| **Показы** | После полезного ответа MGRAM сам отправляет короткую рекламу от имени вашего бота. Оплата за каждый показ. |
| **Бот не ломается** | Если API недоступен или заданий нет, пользователь проходит дальше. |
| **Без лишних запросов** | Тех, кто уже прошёл, модуль не проверяет повторно 10 минут (настраивается). |
| **Вебхуки** | `task.completed` и `task.refunded` на ваш сервер, проверка подписи HMAC-SHA256 одной функцией. |
| **Любой стек** | aiogram 3, python-telegram-bot 20+, синхронный клиент для Flask, Django и скриптов. |

## Установка

```bash
pip install "mgram-sdk[aiogram]"
# python-telegram-bot:  mgram-sdk[ptb]
```

## Ключ API за минуту

1. Откройте [@mgram](https://t.me/mgram?start=add_token-gh_s_ru) и отправьте токен бота из @BotFather — сообщение с токеном сразу удаляется.
2. В @mgram: **Мои ресурсы** → бот → **Задания API пользователям бота ›** → **Ключ API заданий и документация ›** — скопируйте ключ.
3. Положите его в переменную окружения `MGRAM_API_KEY`. Ключ храните только на сервере.

## aiogram 3

```python
import asyncio, os
from aiogram import Bot, Dispatcher, F
from aiogram.types import Message
from mgram_sdk import AsyncMgram
from mgram_sdk.aiogram import MgramGate

bot, dp = Bot(os.environ["BOT_TOKEN"]), Dispatcher()
gate = MgramGate(AsyncMgram(os.environ["MGRAM_API_KEY"]), text="Подпишитесь, чтобы продолжить:")
gate.setup(dp)  # все сообщения проходят через задания спонсоров


@dp.message(F.text)
async def handle(message: Message):
    await message.answer("Готово!")   # полезный ответ вашего бота
    await gate.show_ad(message)       # затем — показ рекламы


asyncio.run(dp.start_polling(bot))
```

Тексты окна, время «прошёл — не спрашивать», команды без проверки:

```python
MgramGate(mgram, text="Подпишитесь на спонсоров:", check_text="✅ Готово", skip_ttl=900, skip_commands=("/help", "/privacy"))
```

## python-telegram-bot

```python
from mgram_sdk.ptb import gate_or_none, keyboard

async def on_text(update, context):
    tasks = await gate_or_none(mgram, update.effective_user)
    if tasks:
        await update.message.reply_text("Подпишитесь, чтобы продолжить:", reply_markup=keyboard(tasks))
        return
    await update.message.reply_text("Готово!")
    await mgram.show_ad(update.effective_user.id, update.message.message_id)
```

Полный пример с кнопкой «Проверить» — [examples/ptb_bot.py](https://github.com/mgram-web/mgram-sdk/blob/main/examples/ptb_bot.py).

## Без фреймворка

```python
from mgram_sdk import Mgram

with Mgram(os.environ["MGRAM_API_KEY"]) as mgram:
    tasks = mgram.get_tasks(user_id, language_code="ru")
    if tasks.skip:
        ...  # пускаем пользователя дальше
    for task in tasks.pending:
        print(task.button_text, task.link)
```

## Mini App

Ключ нельзя класть в страницу. Страница отправляет `Telegram.WebApp.initData` на ваш сервер, сервер передаёт его в MGRAM:

```python
tasks = await mgram.get_tasks(user_id, init_data=init_data_from_page)
```

## Вебхуки вместо опроса

```python
from mgram_sdk import verify_signature, parse_event

if verify_signature(SECRET, headers["X-MGRAM-Timestamp"], body, headers["X-MGRAM-Signature"]):
    event = parse_event(body)   # event.completed / event.refunded / event.task
```

Включить: `Mgram(key).set_webhook("https://example.com/mgram/tasks")` — в ответе придёт `secret`. Пример на FastAPI — [examples/webhook_fastapi.py](https://github.com/mgram-web/mgram-sdk/blob/main/examples/webhook_fastapi.py).

## Сколько это приносит

Доход зависит от живой аудитории бота и от того, сколько заказов подходит ему сейчас — месячную сумму мы не обещаем. Как платят:

| Формат | С какого размера бота | Владельцу |
|---|---|---|
| Задания спонсоров (ОП) | от 10 живых пользователей, сразу после проверки | за каждую подтверждённую подписку и запуск |
| Показы (включаются в @mgram) | с 50 пользователей | за каждые 1000 показов |
| Рассылки (настраиваются в @mgram) | с 50 пользователей | за каждое доставленное письмо |

Актуальные ставки — на [mgram.biz/monetizaciya-telegram-bota](https://mgram.biz/monetizaciya-telegram-bota?utm_source=github&utm_medium=mgram-sdk&utm_campaign=ru&utm_content=rates). Платим только за действия, которые подтвердил Telegram; фермы и повторы не оплачиваются. Вывод — в CryptoBot или USDT (TON), без документов.

## MCP-сервер для ИИ-ассистентов

Рекламодателям: MGRAM подключается к Claude, ChatGPT, Cursor и VS Code как MCP-сервер по адресу `https://mcp.mgram.biz/mcp`. Ассистент считает стоимость, запускает рекламу и следит за заказами, а деньги тратятся только после вашего «да». Как подключить и список инструментов — в [mcp/](https://github.com/mgram-web/mgram-sdk/tree/main/mcp).

## Готовые шаблоны на разных языках

| Язык | Репозиторий | Что внутри |
|---|---|---|
| Русский | [monetizaciya-telegram-bota](https://github.com/mgram-web/monetizaciya-telegram-bota) | шаблон бота aiogram 3, обязательная подписка, показы, тесты |
| English | [telegram-bot-monetization](https://github.com/mgram-web/telegram-bot-monetization) | шаблон бота aiogram 3, обязательная подписка, показы, тесты |
| Español | [monetizar-bot-telegram](https://github.com/mgram-web/monetizar-bot-telegram) | шаблон бота aiogram 3, обязательная подписка, показы, тесты |
| Português | [ganhar-dinheiro-bot-telegram](https://github.com/mgram-web/ganhar-dinheiro-bot-telegram) | шаблон бота aiogram 3, обязательная подписка, показы, тесты |
| Bahasa Indonesia | [monetisasi-bot-telegram](https://github.com/mgram-web/monetisasi-bot-telegram) | шаблон бота aiogram 3, обязательная подписка, показы, тесты |
| Türkçe | [telegram-bot-para-kazanma](https://github.com/mgram-web/telegram-bot-para-kazanma) | шаблон бота aiogram 3, обязательная подписка, показы, тесты |

## Контакты

| | |
|---|---|
| Бот | [@mgram](https://t.me/mgram?start=gh_s_ru_contacts) |
| Поддержка | [support@mgram.biz](mailto:support@mgram.biz) |

## Ссылки

- Сайт: [mgram.biz](https://mgram.biz/?utm_source=github&utm_medium=mgram-sdk&utm_campaign=ru&utm_content=links) · Бот: [@mgram](https://t.me/mgram?start=gh_s_ru_links) · Новости: [@mgram_channel](https://t.me/mgram_channel) · Чат: [@mgram_chat](https://t.me/mgram_chat)
- Документация API: [api.mgram.biz](https://api.mgram.biz/?utm_source=github&utm_medium=mgram-sdk&utm_campaign=ru&utm_content=links) · OpenAPI: [mgram.biz/openapi.json](https://mgram.biz/openapi.json)
- Примеры на Node.js (grammY, Telegraf) и для Mini App: [mgram.biz/en/developers](https://mgram.biz/en/developers?utm_source=github&utm_medium=mgram-sdk&utm_campaign=ru&utm_content=links)
- Как устроен API, по шагам: [API монетизации Telegram-бота](https://mgram.biz/blog/api-monetizacii-telegram-bota?utm_source=github&utm_medium=mgram-sdk&utm_campaign=ru&utm_content=apiguide)

<sub>MIT © MGRAM</sub>
