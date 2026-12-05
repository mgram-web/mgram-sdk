"""Бот на python-telegram-bot 21 с монетизацией MGRAM.

    pip install "mgram-sdk[ptb] @ git+https://github.com/mgram-web/mgram-sdk"
    BOT_TOKEN=... MGRAM_API_KEY=... python examples/ptb_bot.py
"""
import os

from telegram import Update
from telegram.ext import Application, CallbackQueryHandler, ContextTypes, MessageHandler, filters

from mgram_sdk import AsyncMgram
from mgram_sdk.ptb import CHECK_DATA, gate_or_none, keyboard

mgram = AsyncMgram(os.environ["MGRAM_API_KEY"])


async def on_text(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    tasks = await gate_or_none(mgram, update.effective_user)
    if tasks:
        await update.message.reply_text("Чтобы продолжить, подпишитесь на каналы спонсоров:", reply_markup=keyboard(tasks))
        return
    await update.message.reply_text(f"Готово: {update.message.text}")
    await mgram.show_ad(update.effective_user.id, update.message.message_id)


async def on_check(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    q = update.callback_query
    tasks = await mgram.check_tasks(q.from_user.id)
    if tasks.skip:
        await q.answer()
        await q.edit_message_text("Спасибо! Доступ открыт — повторите запрос.")
    else:
        await q.answer("Выполнены не все задания", show_alert=True)


app = Application.builder().token(os.environ["BOT_TOKEN"]).build()
app.add_handler(CallbackQueryHandler(on_check, pattern=f"^{CHECK_DATA}$"))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, on_text))

if __name__ == "__main__":
    app.run_polling()
