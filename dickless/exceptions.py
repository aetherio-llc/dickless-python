from __future__ import annotations


class DicklessError(Exception):
    """Base exception for dickless.io API errors.

    Attributes:
        code: The error code returned by the API.
        message: A human-readable error message.
    """

    def __init__(self, code: str, message: str) -> None:
        self.code = code
        self.message = message
        super().__init__(f"[{code}] {message}")
