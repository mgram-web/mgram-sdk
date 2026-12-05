<p align="center">[Русский](README.md) · [English](README.en.md) · [Español](README.es.md) · [Português](README.pt.md) · [Bahasa Indonesia](README.id.md) · **Türkçe**</p>

<p align="center">
  <img src="assets/banner.png" alt="mgram-sdk — Telegram botu para kazanma: sponsor görevleri ve Reply Ads" width="100%">
</p>

<p align="center">
  <a href="https://github.com/mgram-web/mgram-sdk/actions/workflows/ci.yml"><img alt="tests" src="https://github.com/mgram-web/mgram-sdk/actions/workflows/ci.yml/badge.svg"></a>
  <img alt="Python 3.10+" src="https://img.shields.io/badge/python-3.10%2B-f2c94c?labelColor=111111">
  <img alt="aiogram 3" src="https://img.shields.io/badge/aiogram-3.x-f2c94c?labelColor=111111">
  <img alt="python-telegram-bot" src="https://img.shields.io/badge/python--telegram--bot-20%2B-f2c94c?labelColor=111111">
  <a href="LICENSE"><img alt="MIT" src="https://img.shields.io/badge/license-MIT-f2c94c?labelColor=111111"></a>
  <a href="https://t.me/mgram?start=gh_s_tr_badge"><img alt="@mgram" src="https://img.shields.io/badge/Telegram-@mgram-f2c94c?labelColor=111111&logo=telegram&logoColor=white"></a>
</p>

# mgram-sdk

**Telegram botunuzu gelir kaynağına dönüştüren bir Python modülü.** Botu [MGRAM](https://mgram.biz/tr?utm_source=github&utm_medium=mgram-sdk&utm_campaign=tr&utm_content=lead) reklam ağına bağlar: cevaptan önce sponsor görevleri (zorunlu abonelik) ve cevaptan sonra reklam. Bot sahibi **her yerleşimden %70** alır — ilk kullanıcıdan itibaren, ödemeler USDT ile.

```python
gate = MgramGate(AsyncMgram(MGRAM_API_KEY))
gate.setup(dp)              # sponsor görevleri + «Kontrol et» butonu — tek satır
await gate.show_ad(message) # faydalı bir cevaptan sonra reklam
```

---

## Neler yapar

| | |
|---|---|
| 🧩 **Sponsor görevleri** | Bot cevap vermeden önce «kanala katıl / botu başlat» butonlarını gösterir. Telegram'ın onayladığı her görev için kazanırsınız. |
| 📣 **Reply Ads** | Faydalı bir cevaptan sonra MGRAM, kısa bir reklamı botunuzun kendisinden gönderir. Gösterim başına ödenir. |
| 🛡 **Bot asla bozulmaz** | API yanıt vermezse veya görev yoksa kullanıcı devam eder. |
| ⚡ **Gereksiz istek yok** | Geçmiş kullanıcılar 10 dakika boyunca tekrar kontrol edilmez (ayarlanabilir). |
| 🔐 **Webhook'lar** | `task.completed` ve `task.refunded` sunucunuza; HMAC-SHA256 imzası tek fonksiyonla doğrulanır. |
| 🐍 **Her yapıyla uyumlu** | aiogram 3, python-telegram-bot 20+, Flask, Django ve betikler için senkron istemci. |

## Kurulum

```bash
pip install "mgram-sdk[aiogram] @ git+https://github.com/mgram-web/mgram-sdk"
# python-telegram-bot:  mgram-sdk[ptb]
```

## Bir dakikada API anahtarı

1. [@mgram](https://t.me/mgram?start=add_token-gh_s_tr) açın ve @BotFather'dan aldığınız bot token'ını gönderin — mesaj hemen silinir.
2. @mgram'da: **bot istatistikleri → Settings → API access** — anahtarı kopyalayın.
3. `MGRAM_API_KEY` ortam değişkenine koyun. Anahtarı yalnızca sunucunuzda tutun.

## aiogram 3

```python
import asyncio, os
from aiogram import Bot, Dispatcher, F
from aiogram.types import Message
from mgram_sdk import AsyncMgram
from mgram_sdk.aiogram import MgramGate

bot, dp = Bot(os.environ["BOT_TOKEN"]), Dispatcher()
gate = MgramGate(AsyncMgram(os.environ["MGRAM_API_KEY"]), text="Devam etmek için sponsorlarımıza katılın:")
gate.setup(dp)  # tüm mesajlar sponsor görevlerinden geçer


@dp.message(F.text)
async def handle(message: Message):
    await message.answer("Tamam!")   # botunuzun faydalı cevabı
    await gate.show_ad(message)       # ardından reklam


asyncio.run(dp.start_polling(bot))
```

Pencere metinleri, tekrar sormama süresi ve kontrolsüz komutlar:

```python
MgramGate(mgram, text="Sponsorlarımıza katılın:", check_text="✅ Tamam", skip_ttl=900, skip_commands=("/help", "/privacy"))
```

## python-telegram-bot

```python
from mgram_sdk.ptb import gate_or_none, keyboard

async def on_text(update, context):
    tasks = await gate_or_none(mgram, update.effective_user)
    if tasks:
        await update.message.reply_text("Devam etmek için sponsorlarımıza katılın:", reply_markup=keyboard(tasks))
        return
    await update.message.reply_text("Tamam!")
    await mgram.show_ad(update.effective_user.id, update.message.message_id)
```

«Kontrol et» butonlu tam örnek: [examples/ptb_bot.py](examples/ptb_bot.py).

## Framework olmadan

```python
from mgram_sdk import Mgram

with Mgram(os.environ["MGRAM_API_KEY"]) as mgram:
    tasks = mgram.get_tasks(user_id, language_code="tr")
    if tasks.skip:
        ...  # kullanıcıyı geçir
    for task in tasks.pending:
        print(task.button_text, task.link)
```

## Mini App

Anahtarı asla sayfaya koymayın. Sayfa `Telegram.WebApp.initData` değerini sunucunuza gönderir, sunucu da MGRAM'a iletir:

```python
tasks = await mgram.get_tasks(user_id, init_data=init_data_from_page)
```

## Sorgulama yerine webhook

```python
from mgram_sdk import verify_signature, parse_event

if verify_signature(SECRET, headers["X-MGRAM-Timestamp"], body, headers["X-MGRAM-Signature"]):
    event = parse_event(body)   # event.completed / event.refunded / event.task
```

Açmak için: `Mgram(key).set_webhook("https://example.com/mgram/tasks")` — yanıtta `secret` gelir. FastAPI örneği: [examples/webhook_fastapi.py](examples/webhook_fastapi.py).

## Ne kadar kazandırır

Gelir, botunuzun aktif kitlesine ve şu anda ona uyan kampanya sayısına bağlıdır — aylık bir rakam vaat etmiyoruz. Ödenenler:

| Format | Bot büyüklüğü | Sahibe |
|---|---|---|
| Sponsor görevleri | ilk kullanıcıdan | onaylanan her abonelik ve başlatma için |
| Reply Ads | 50 kullanıcıdan | her 1.000 gösterim için |
| Toplu mesaj (@mgram'da) | 50 kullanıcıdan | teslim edilen her mesaj için |

Güncel ücretler: [mgram.biz/tr/telegram-bot-para-kazanma](https://mgram.biz/tr/telegram-bot-para-kazanma?utm_source=github&utm_medium=mgram-sdk&utm_campaign=tr&utm_content=rates). Yalnızca Telegram'ın onayladığı işlemler ödenir; çiftlik hesaplar ve tekrarlar ödenmez. Ödemeler CryptoBot'a veya USDT'ye (TON), belge gerekmez. Bugün kampanyaların çoğu Rusça konuşan reklamverenlerden gelir.

## Bağlantılar

- 🌐 Site: [mgram.biz](https://mgram.biz/tr?utm_source=github&utm_medium=mgram-sdk&utm_campaign=tr&utm_content=links) · 🤖 Bot: [@mgram](https://t.me/mgram?start=gh_s_tr_links) · 📢 Haberler: [@mgram_channel](https://t.me/mgram_channel) · 💬 Sohbet: [@mgram_chat](https://t.me/mgram_chat)
- 📚 API referansı: [api.mgram.biz](https://api.mgram.biz/?utm_source=github&utm_medium=mgram-sdk&utm_campaign=tr&utm_content=links) · OpenAPI: [mgram.biz/openapi.json](https://mgram.biz/openapi.json)
- 🧑‍💻 Node.js (grammY, Telegraf) ve Mini App örnekleri: [mgram.biz/en/developers](https://mgram.biz/en/developers?utm_source=github&utm_medium=mgram-sdk&utm_campaign=tr&utm_content=links)

<sub>MIT © MGRAM</sub>
