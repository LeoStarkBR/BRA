"""Custom exceptions and handlers."""
from fastapi import HTTPException


class NotFoundError(HTTPException):
    def __init__(self, detail: str = "Not found") -> None:
        super().__init__(status_code=404, detail=detail)
