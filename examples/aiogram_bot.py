"""Бот на aiogram 3 с монетизацией MGRAM: задания спонсоров перед ответом и показ рекламы после него.

    pip install "mgram-sdk[aiogram] @ git+https://github.com/mgram-web/mgram-sdk"
    BOT_TOKEN=... MGRAM_API_KEY=... python examples/aiogram_bot.py
"""
import asyncio
import os

from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart
from aiogram.types import Message

from mgram_sdk import AsyncMgram
from mgram_sdk.aiogram import MgramGate

bot = Bot(os.environ["BOT_TOKEN"])
dp = Dispatcher()
# ключ: @mgram → Мои ресурсы → бот → Задания API пользователям бота → Ключ API заданий и документация
mgram = AsyncMgram(os.environ["MGRAM_API_KEY"])
gate = MgramGate(mgram)
gate.setup(dp)  # 1 строка: задания спонсоров до ответа + кнопка «Проверить»


@dp.message(CommandStart())
async def start(message: Message) -> None:
    await message.answer("Привет! Пришлите ссылку на видео — я его скачаю.")


@dp.message(F.text)
async def handle(message: Message) -> None:
    await message.answer(f"Готово: {message.text}")  # полезный ответ вашего бота
    await gate.show_ad(message)                      # затем — показ рекламы (оплата за каждый показ)


async def main() -> None:
    try:
        await dp.start_polling(bot)
    finally:
        await mgram.aclose()


if __name__ == "__main__":
    asyncio.run(main())
