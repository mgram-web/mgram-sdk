"""Приём событий MGRAM (task.completed / task.refunded) без опроса /tasks/check.

    pip install "mgram-sdk @ git+https://github.com/mgram-web/mgram-sdk" fastapi uvicorn
    MGRAM_WEBHOOK_SECRET=... uvicorn examples.webhook_fastapi:app

Адрес вебхука один раз: Mgram(key).set_webhook("https://example.com/mgram/tasks") → в ответе secret.
"""
import os

from fastapi import FastAPI, HTTPException, Request

from mgram_sdk import parse_event, verify_signature

SECRET = os.environ["MGRAM_WEBHOOK_SECRET"]
app = FastAPI()


@app.post("/mgram/tasks", status_code=204)
async def mgram_tasks(request: Request) -> None:
    body = await request.body()
    if not verify_signature(SECRET, request.headers.get("X-MGRAM-Timestamp", ""), body,
                            request.headers.get("X-MGRAM-Signature", "")):
        raise HTTPException(401, "bad signature")
    event = parse_event(body)
    if event.completed and event.skip:
        ...  # пользователь выполнил все задания — можно сразу открыть ему доступ
    elif event.refunded:
        ...  # отписался в течение срока удержания — выплата отменена
