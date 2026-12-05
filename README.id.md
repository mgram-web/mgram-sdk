<p align="center">[Русский](README.md) · [English](README.en.md) · [Español](README.es.md) · [Português](README.pt.md) · **Bahasa Indonesia** · [Türkçe](README.tr.md)</p>

<p align="center">
  <img src="assets/banner.png" alt="mgram-sdk — monetisasi bot Telegram: tugas sponsor dan Reply Ads" width="100%">
</p>

<p align="center">
  <a href="https://github.com/mgram-web/mgram-sdk/actions/workflows/ci.yml"><img alt="tests" src="https://github.com/mgram-web/mgram-sdk/actions/workflows/ci.yml/badge.svg"></a>
  <img alt="Python 3.10+" src="https://img.shields.io/badge/python-3.10%2B-f2c94c?labelColor=111111">
  <img alt="aiogram 3" src="https://img.shields.io/badge/aiogram-3.x-f2c94c?labelColor=111111">
  <img alt="python-telegram-bot" src="https://img.shields.io/badge/python--telegram--bot-20%2B-f2c94c?labelColor=111111">
  <a href="LICENSE"><img alt="MIT" src="https://img.shields.io/badge/license-MIT-f2c94c?labelColor=111111"></a>
  <a href="https://t.me/mgram?start=gh_s_id_badge"><img alt="@mgram" src="https://img.shields.io/badge/Telegram-@mgram-f2c94c?labelColor=111111&logo=telegram&logoColor=white"></a>
</p>

# mgram-sdk

**Modul Python yang mengubah bot Telegram Anda menjadi sumber penghasilan.** Modul ini menghubungkan bot ke jaringan iklan [MGRAM](https://mgram.biz/id?utm_source=github&utm_medium=mgram-sdk&utm_campaign=id&utm_content=lead): tugas sponsor sebelum bot menjawab (langganan wajib) dan iklan setelahnya. Pemilik bot mendapat **70% dari setiap iklan** — sejak pengguna pertama, penarikan dalam USDT.

```python
gate = MgramGate(AsyncMgram(MGRAM_API_KEY))
gate.setup(dp)              # tugas sponsor + tombol «Cek» — satu baris
await gate.show_ad(message) # iklan setelah jawaban yang berguna
```

---

## Fitur

| | |
|---|---|
| 🧩 **Tugas sponsor** | Sebelum menjawab, bot menampilkan tombol «gabung channel / start bot». Anda dibayar untuk setiap tugas yang dikonfirmasi Telegram. |
| 📣 **Reply Ads** | Setelah jawaban yang berguna, MGRAM mengirim iklan singkat dari bot Anda sendiri. Dibayar per tayangan. |
| 🛡 **Bot tidak pernah rusak** | Jika API tidak merespons atau tidak ada tugas, pengguna tetap lanjut. |
| ⚡ **Tanpa panggilan berlebih** | Pengguna yang sudah lolos tidak dicek ulang selama 10 menit (bisa diatur). |
| 🔐 **Webhook** | `task.completed` dan `task.refunded` ke server Anda; tanda tangan HMAC-SHA256 dicek dengan satu fungsi. |
| 🐍 **Stack apa saja** | aiogram 3, python-telegram-bot 20+, klien sinkron untuk Flask, Django, dan skrip. |

## Instalasi

```bash
pip install "mgram-sdk[aiogram] @ git+https://github.com/mgram-web/mgram-sdk"
# python-telegram-bot:  mgram-sdk[ptb]
```

## API key dalam satu menit

1. Buka [@mgram](https://t.me/mgram?start=add_token-gh_s_id) dan kirim token bot Anda dari @BotFather — pesannya langsung dihapus.
2. Di @mgram: **statistik bot → Settings → API access** — salin key-nya.
3. Simpan di variabel lingkungan `MGRAM_API_KEY`. Simpan key hanya di server Anda.

## aiogram 3

```python
import asyncio, os
from aiogram import Bot, Dispatcher, F
from aiogram.types import Message
from mgram_sdk import AsyncMgram
from mgram_sdk.aiogram import MgramGate

bot, dp = Bot(os.environ["BOT_TOKEN"]), Dispatcher()
gate = MgramGate(AsyncMgram(os.environ["MGRAM_API_KEY"]), text="Gabung ke sponsor kami untuk melanjutkan:")
gate.setup(dp)  # semua pesan melewati tugas sponsor


@dp.message(F.text)
async def handle(message: Message):
    await message.answer("Selesai!")   # jawaban berguna dari bot Anda
    await gate.show_ad(message)       # lalu iklan


asyncio.run(dp.start_polling(bot))
```

Teks jendela, waktu tanpa cek ulang, dan perintah tanpa gerbang:

```python
MgramGate(mgram, text="Gabung ke sponsor kami:", check_text="✅ Selesai", skip_ttl=900, skip_commands=("/help", "/privacy"))
```

## python-telegram-bot

```python
from mgram_sdk.ptb import gate_or_none, keyboard

async def on_text(update, context):
    tasks = await gate_or_none(mgram, update.effective_user)
    if tasks:
        await update.message.reply_text("Gabung ke sponsor kami untuk melanjutkan:", reply_markup=keyboard(tasks))
        return
    await update.message.reply_text("Selesai!")
    await mgram.show_ad(update.effective_user.id, update.message.message_id)
```

Contoh lengkap dengan tombol «Cek»: [examples/ptb_bot.py](examples/ptb_bot.py).

## Tanpa framework

```python
from mgram_sdk import Mgram

with Mgram(os.environ["MGRAM_API_KEY"]) as mgram:
    tasks = mgram.get_tasks(user_id, language_code="id")
    if tasks.skip:
        ...  # biarkan pengguna lanjut
    for task in tasks.pending:
        print(task.button_text, task.link)
```

## Mini App

Jangan pernah menaruh key di halaman. Halaman mengirim `Telegram.WebApp.initData` ke server Anda, lalu server meneruskannya ke MGRAM:

```python
tasks = await mgram.get_tasks(user_id, init_data=init_data_from_page)
```

## Webhook, bukan polling

```python
from mgram_sdk import verify_signature, parse_event

if verify_signature(SECRET, headers["X-MGRAM-Timestamp"], body, headers["X-MGRAM-Signature"]):
    event = parse_event(body)   # event.completed / event.refunded / event.task
```

Aktifkan: `Mgram(key).set_webhook("https://example.com/mgram/tasks")` — respons berisi `secret`. Contoh FastAPI: [examples/webhook_fastapi.py](examples/webhook_fastapi.py).

## Berapa penghasilannya

Penghasilan bergantung pada audiens aktif bot Anda dan berapa banyak kampanye yang cocok saat ini — kami tidak menjanjikan angka bulanan. Yang dibayar:

| Format | Mulai dari | Untuk pemilik |
|---|---|---|
| Tugas sponsor | pengguna pertama | per langganan dan start yang dikonfirmasi |
| Reply Ads | 50 pengguna | per 1.000 tayangan |
| Broadcast (diatur di @mgram) | 50 pengguna | per pesan terkirim |

Tarif terbaru: [mgram.biz/id/monetisasi-bot-telegram](https://mgram.biz/id/monetisasi-bot-telegram?utm_source=github&utm_medium=mgram-sdk&utm_campaign=id&utm_content=rates). Hanya tindakan yang dikonfirmasi Telegram yang dibayar; akun farm dan pengulangan tidak. Penarikan ke CryptoBot atau USDT (TON), tanpa dokumen. Saat ini sebagian besar kampanye berasal dari pengiklan berbahasa Rusia.

## Tautan

- 🌐 Situs: [mgram.biz](https://mgram.biz/id?utm_source=github&utm_medium=mgram-sdk&utm_campaign=id&utm_content=links) · 🤖 Bot: [@mgram](https://t.me/mgram?start=gh_s_id_links) · 📢 Berita: [@mgram_channel](https://t.me/mgram_channel) · 💬 Obrolan: [@mgram_chat](https://t.me/mgram_chat)
- 📚 Referensi API: [api.mgram.biz](https://api.mgram.biz/?utm_source=github&utm_medium=mgram-sdk&utm_campaign=id&utm_content=links) · OpenAPI: [mgram.biz/openapi.json](https://mgram.biz/openapi.json)
- 🧑‍💻 Contoh Node.js (grammY, Telegraf) dan Mini App: [mgram.biz/en/developers](https://mgram.biz/en/developers?utm_source=github&utm_medium=mgram-sdk&utm_campaign=id&utm_content=links)

<sub>MIT © MGRAM</sub>
