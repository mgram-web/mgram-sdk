"""Минимальный пример без фреймворка: задания и показ для одного пользователя."""
import os

from mgram_sdk import Mgram

with Mgram(os.environ["MGRAM_API_KEY"]) as mgram:
    tasks = mgram.get_tasks(123456789, language_code="ru")
    if tasks.skip:
        print("Заданий нет — пускаем пользователя дальше")
    for t in tasks.pending:
        print(f"{t.button_text}: {t.link}")
