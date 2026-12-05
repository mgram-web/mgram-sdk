<p align="center">[Русский](README.md) · [English](README.en.md) · [Español](README.es.md) · **Português** · [Bahasa Indonesia](README.id.md) · [Türkçe](README.tr.md)</p>

<p align="center">
  <img src="assets/banner.png" alt="mgram-sdk — monetização de bots do Telegram: tarefas de patrocinadores e Reply Ads" width="100%">
</p>

<p align="center">
  <a href="https://github.com/mgram-web/mgram-sdk/actions/workflows/ci.yml"><img alt="tests" src="https://github.com/mgram-web/mgram-sdk/actions/workflows/ci.yml/badge.svg"></a>
  <img alt="Python 3.10+" src="https://img.shields.io/badge/python-3.10%2B-f2c94c?labelColor=111111">
  <img alt="aiogram 3" src="https://img.shields.io/badge/aiogram-3.x-f2c94c?labelColor=111111">
  <img alt="python-telegram-bot" src="https://img.shields.io/badge/python--telegram--bot-20%2B-f2c94c?labelColor=111111">
  <a href="LICENSE"><img alt="MIT" src="https://img.shields.io/badge/license-MIT-f2c94c?labelColor=111111"></a>
  <a href="https://t.me/mgram?start=gh_s_pt_badge"><img alt="@mgram" src="https://img.shields.io/badge/Telegram-@mgram-f2c94c?labelColor=111111&logo=telegram&logoColor=white"></a>
</p>

# mgram-sdk

**Um módulo Python que transforma o seu bot do Telegram em fonte de renda.** Ele conecta o bot à rede de anúncios [MGRAM](https://mgram.biz/pt?utm_source=github&utm_medium=mgram-sdk&utm_campaign=pt&utm_content=lead): tarefas de patrocinadores antes da sua resposta (inscrição obrigatória) e um anúncio depois. O dono do bot recebe **70% de cada anúncio** — desde o primeiro usuário, com saques em USDT.

```python
gate = MgramGate(AsyncMgram(MGRAM_API_KEY))
gate.setup(dp)              # tarefas de patrocinadores + botão «Verificar» — uma linha
await gate.show_ad(message) # um anúncio após uma resposta útil
```

---

## O que ele faz

| | |
|---|---|
| 🧩 **Tarefas de patrocinadores** | Antes de responder, o bot mostra botões «entre no canal / inicie o bot». Você ganha a cada tarefa que o Telegram confirma. |
| 📣 **Reply Ads** | Depois de uma resposta útil, o MGRAM envia um anúncio curto pelo seu próprio bot. Pago por impressão. |
| 🛡 **Seu bot nunca quebra** | Se a API cair ou não houver tarefas, o usuário segue normalmente. |
| ⚡ **Sem chamadas a mais** | Quem já passou não é verificado de novo por 10 minutos (configurável). |
| 🔐 **Webhooks** | `task.completed` e `task.refunded` no seu servidor; assinatura HMAC-SHA256 verificada com uma função. |
| 🐍 **Qualquer stack** | aiogram 3, python-telegram-bot 20+, cliente síncrono para Flask, Django e scripts. |

## Instalação

```bash
pip install "mgram-sdk[aiogram] @ git+https://github.com/mgram-web/mgram-sdk"
# python-telegram-bot:  mgram-sdk[ptb]
```

## Chave de API em um minuto

1. Abra [@mgram](https://t.me/mgram?start=add_token-gh_s_pt) e envie o token do seu bot do @BotFather — a mensagem é apagada na hora.
2. No @mgram: **estatísticas do bot → Settings → API access** — copie a chave.
3. Coloque-a na variável de ambiente `MGRAM_API_KEY`. Guarde a chave só no seu servidor.

## aiogram 3

```python
import asyncio, os
from aiogram import Bot, Dispatcher, F
from aiogram.types import Message
from mgram_sdk import AsyncMgram
from mgram_sdk.aiogram import MgramGate

bot, dp = Bot(os.environ["BOT_TOKEN"]), Dispatcher()
gate = MgramGate(AsyncMgram(os.environ["MGRAM_API_KEY"]), text="Entre nos nossos patrocinadores para continuar:")
gate.setup(dp)  # todas as mensagens passam pelas tarefas de patrocinadores


@dp.message(F.text)
async def handle(message: Message):
    await message.answer("Pronto!")   # a resposta útil do seu bot
    await gate.show_ad(message)       # e depois, um anúncio


asyncio.run(dp.start_polling(bot))
```

Textos da janela, tempo sem nova verificação e comandos sem a barreira:

```python
MgramGate(mgram, text="Entre nos nossos patrocinadores:", check_text="✅ Pronto", skip_ttl=900, skip_commands=("/help", "/privacy"))
```

## python-telegram-bot

```python
from mgram_sdk.ptb import gate_or_none, keyboard

async def on_text(update, context):
    tasks = await gate_or_none(mgram, update.effective_user)
    if tasks:
        await update.message.reply_text("Entre nos nossos patrocinadores para continuar:", reply_markup=keyboard(tasks))
        return
    await update.message.reply_text("Pronto!")
    await mgram.show_ad(update.effective_user.id, update.message.message_id)
```

Exemplo completo com o botão «Verificar»: [examples/ptb_bot.py](examples/ptb_bot.py).

## Sem framework

```python
from mgram_sdk import Mgram

with Mgram(os.environ["MGRAM_API_KEY"]) as mgram:
    tasks = mgram.get_tasks(user_id, language_code="pt")
    if tasks.skip:
        ...  # deixamos o usuário passar
    for task in tasks.pending:
        print(task.button_text, task.link)
```

## Mini App

Nunca coloque a chave na página. A página envia `Telegram.WebApp.initData` ao seu servidor, e o servidor repassa ao MGRAM:

```python
tasks = await mgram.get_tasks(user_id, init_data=init_data_from_page)
```

## Webhooks em vez de consultas

```python
from mgram_sdk import verify_signature, parse_event

if verify_signature(SECRET, headers["X-MGRAM-Timestamp"], body, headers["X-MGRAM-Signature"]):
    event = parse_event(body)   # event.completed / event.refunded / event.task
```

Para ativar: `Mgram(key).set_webhook("https://example.com/mgram/tasks")` — a resposta traz o `secret`. Exemplo com FastAPI: [examples/webhook_fastapi.py](examples/webhook_fastapi.py).

## Quanto rende

A renda depende do público ativo do seu bot e de quantas campanhas combinam com ele no momento — não prometemos valor mensal. O que é pago:

| Formato | A partir de | Para o dono |
|---|---|---|
| Tarefas de patrocinadores | o primeiro usuário | por inscrição e início confirmados |
| Reply Ads | 50 usuários | a cada 1.000 impressões |
| Disparos (no @mgram) | 50 usuários | por mensagem entregue |

Valores atuais: [mgram.biz/pt/monetizar-bot-telegram](https://mgram.biz/pt/monetizar-bot-telegram?utm_source=github&utm_medium=mgram-sdk&utm_campaign=pt&utm_content=rates). Só são pagas ações que o Telegram confirma; fazendas e repetições, não. Saques para CryptoBot ou USDT (TON), sem documentos. Hoje a maioria das campanhas vem de anunciantes que falam russo.

## Links

- 🌐 Site: [mgram.biz](https://mgram.biz/pt?utm_source=github&utm_medium=mgram-sdk&utm_campaign=pt&utm_content=links) · 🤖 Bot: [@mgram](https://t.me/mgram?start=gh_s_pt_links) · 📢 Novidades: [@mgram_channel](https://t.me/mgram_channel) · 💬 Chat: [@mgram_chat](https://t.me/mgram_chat)
- 📚 Referência da API: [api.mgram.biz](https://api.mgram.biz/?utm_source=github&utm_medium=mgram-sdk&utm_campaign=pt&utm_content=links) · OpenAPI: [mgram.biz/openapi.json](https://mgram.biz/openapi.json)
- 🧑‍💻 Exemplos em Node.js (grammY, Telegraf) e para Mini Apps: [mgram.biz/en/developers](https://mgram.biz/en/developers?utm_source=github&utm_medium=mgram-sdk&utm_campaign=pt&utm_content=links)

<sub>MIT © MGRAM</sub>
