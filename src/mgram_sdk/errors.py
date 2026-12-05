from __future__ import annotations


class MgramError(Exception):
    """Ошибка API MGRAM: {"ok": false, "error": {"code", "message"}} или сетевая ошибка (code="network")."""

    def __init__(self, code: str, message: str = "", status: int | None = None) -> None:
        super().__init__(f"{code}: {message}" if message else code)
        self.code = code
        self.message = message
        self.status = status
