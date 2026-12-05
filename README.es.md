<p align="center">[Русский](README.md) · [English](README.en.md) · **Español** · [Português](README.pt.md) · [Bahasa Indonesia](README.id.md) · [Türkçe](README.tr.md)</p>

<p align="center">
  <img src="assets/banner.png" alt="mgram-sdk — monetización de bots de Telegram: tareas de patrocinadores y Reply Ads" width="100%">
</p>

<p align="center">
  <a href="https://github.com/mgram-web/mgram-sdk/actions/workflows/ci.yml"><img alt="tests" src="https://github.com/mgram-web/mgram-sdk/actions/workflows/ci.yml/badge.svg"></a>
  <img alt="Python 3.10+" src="https://img.shields.io/badge/python-3.10%2B-f2c94c?labelColor=111111">
  <img alt="aiogram 3" src="https://img.shields.io/badge/aiogram-3.x-f2c94c?labelColor=111111">
  <img alt="python-telegram-bot" src="https://img.shields.io/badge/python--telegram--bot-20%2B-f2c94c?labelColor=111111">
  <a href="LICENSE"><img alt="MIT" src="https://img.shields.io/badge/license-MIT-f2c94c?labelColor=111111"></a>
  <a href="https://t.me/mgram?start=gh_s_es_badge"><img alt="@mgram" src="https://img.shields.io/badge/Telegram-@mgram-f2c94c?labelColor=111111&logo=telegram&logoColor=white"></a>
</p>

# mgram-sdk

**Un módulo de Python que convierte tu bot de Telegram en una fuente de ingresos.** Conecta tu bot a la red publicitaria [MGRAM](https://mgram.biz/es?utm_source=github&utm_medium=mgram-sdk&utm_campaign=es&utm_content=lead): tareas de patrocinadores antes de tu respuesta (suscripción obligatoria) y un anuncio después. El dueño del bot recibe el **70% de cada anuncio**, desde el primer usuario, con retiros en USDT.

```python
gate = MgramGate(AsyncMgram(MGRAM_API_KEY))
gate.setup(dp)              # tareas de patrocinadores + botón «Comprobar» — una línea
await gate.show_ad(message) # un anuncio tras una respuesta útil
```

---

## Qué hace

| | |
|---|---|
| 🧩 **Tareas de patrocinadores** | Antes de responder, el bot muestra botones «únete al canal / inicia el bot». Ganas por cada tarea que Telegram confirma. |
| 📣 **Reply Ads** | Tras una respuesta útil, MGRAM envía un anuncio breve desde tu propio bot. Se paga por impresión. |
| 🛡 **Tu bot nunca se rompe** | Si la API no responde o no hay tareas, el usuario sigue adelante. |
| ⚡ **Sin llamadas de más** | A quien ya pasó no se le vuelve a comprobar durante 10 minutos (configurable). |
| 🔐 **Webhooks** | `task.completed` y `task.refunded` a tu servidor; firma HMAC-SHA256 verificada con una función. |
| 🐍 **Cualquier stack** | aiogram 3, python-telegram-bot 20+, cliente síncrono para Flask, Django y scripts. |

## Instalación

```bash
pip install "mgram-sdk[aiogram] @ git+https://github.com/mgram-web/mgram-sdk"
# python-telegram-bot:  mgram-sdk[ptb]
```

## Clave de API en un minuto

1. Abre [@mgram](https://t.me/mgram?start=add_token-gh_s_es) y envía el token de tu bot de @BotFather: el mensaje se borra al instante.
2. En @mgram: **estadísticas del bot → Settings → API access**; copia la clave.
3. Guárdala en la variable de entorno `MGRAM_API_KEY`. La clave solo debe estar en tu servidor.

## aiogram 3

```python
import asyncio, os
from aiogram import Bot, Dispatcher, F
from aiogram.types import Message
from mgram_sdk import AsyncMgram
from mgram_sdk.aiogram import MgramGate

bot, dp = Bot(os.environ["BOT_TOKEN"]), Dispatcher()
gate = MgramGate(AsyncMgram(os.environ["MGRAM_API_KEY"]), text="Únete a nuestros patrocinadores para continuar:")
gate.setup(dp)  # todos los mensajes pasan por las tareas de patrocinadores


@dp.message(F.text)
async def handle(message: Message):
    await message.answer("¡Listo!")   # la respuesta útil de tu bot
    await gate.show_ad(message)       # y después, un anuncio


asyncio.run(dp.start_polling(bot))
```

Textos de la ventana, tiempo sin volver a comprobar y comandos sin la puerta:

```python
MgramGate(mgram, text="Únete a nuestros patrocinadores:", check_text="✅ Listo", skip_ttl=900, skip_commands=("/help", "/privacy"))
```

## python-telegram-bot

```python
from mgram_sdk.ptb import gate_or_none, keyboard

async def on_text(update, context):
    tasks = await gate_or_none(mgram, update.effective_user)
    if tasks:
        await update.message.reply_text("Únete a nuestros patrocinadores para continuar:", reply_markup=keyboard(tasks))
        return
    await update.message.reply_text("¡Listo!")
    await mgram.show_ad(update.effective_user.id, update.message.message_id)
```

Ejemplo completo con el botón «Comprobar»: [examples/ptb_bot.py](examples/ptb_bot.py).

## Sin framework

```python
from mgram_sdk import Mgram

with Mgram(os.environ["MGRAM_API_KEY"]) as mgram:
    tasks = mgram.get_tasks(user_id, language_code="es")
    if tasks.skip:
        ...  # dejamos pasar al usuario
    for task in tasks.pending:
        print(task.button_text, task.link)
```

## Mini App

Nunca pongas la clave en la página. La página envía `Telegram.WebApp.initData` a tu servidor y el servidor se lo pasa a MGRAM:

```python
tasks = await mgram.get_tasks(user_id, init_data=init_data_from_page)
```

## Webhooks en lugar de consultas

```python
from mgram_sdk import verify_signature, parse_event

if verify_signature(SECRET, headers["X-MGRAM-Timestamp"], body, headers["X-MGRAM-Signature"]):
    event = parse_event(body)   # event.completed / event.refunded / event.task
```

Para activarlos: `Mgram(key).set_webhook("https://example.com/mgram/tasks")`; la respuesta trae el `secret`. Ejemplo con FastAPI: [examples/webhook_fastapi.py](examples/webhook_fastapi.py).

## Cuánto paga

Los ingresos dependen de la audiencia activa de tu bot y de cuántas campañas encajan con él en cada momento; no prometemos una cifra mensual. Qué se paga:

| Formato | Desde qué tamaño | Para el dueño |
|---|---|---|
| Tareas de patrocinadores | el primer usuario | por cada suscripción e inicio confirmados |
| Reply Ads | 50 usuarios | por cada 1.000 impresiones |
| Mensajes masivos (en @mgram) | 50 usuarios | por cada mensaje entregado |

Tarifas actuales: [mgram.biz/es/monetizar-bot-telegram](https://mgram.biz/es/monetizar-bot-telegram?utm_source=github&utm_medium=mgram-sdk&utm_campaign=es&utm_content=rates). Solo se pagan acciones que confirma Telegram; las granjas y repeticiones no. Retiros a CryptoBot o USDT (TON), sin documentos. Hoy la mayoría de las campañas son de anunciantes de habla rusa.

## Enlaces

- 🌐 Sitio: [mgram.biz](https://mgram.biz/es?utm_source=github&utm_medium=mgram-sdk&utm_campaign=es&utm_content=links) · 🤖 Bot: [@mgram](https://t.me/mgram?start=gh_s_es_links) · 📢 Noticias: [@mgram_channel](https://t.me/mgram_channel) · 💬 Chat: [@mgram_chat](https://t.me/mgram_chat)
- 📚 Referencia de la API: [api.mgram.biz](https://api.mgram.biz/?utm_source=github&utm_medium=mgram-sdk&utm_campaign=es&utm_content=links) · OpenAPI: [mgram.biz/openapi.json](https://mgram.biz/openapi.json)
- 🧑‍💻 Ejemplos en Node.js (grammY, Telegraf) y para Mini Apps: [mgram.biz/en/developers](https://mgram.biz/en/developers?utm_source=github&utm_medium=mgram-sdk&utm_campaign=es&utm_content=links)

<sub>MIT © MGRAM</sub>
