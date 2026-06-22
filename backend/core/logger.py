"""Structured JSON logger for the application."""
import logging
import json


def _json_formatter(record: logging.LogRecord) -> str:
    payload = {
        "name": record.name,
        "level": record.levelname,
        "message": record.getMessage(),
        "time": record.asctime if hasattr(record, "asctime") else None,
    }
    if record.exc_info:
        payload["exc_info"] = logging.Formatter().formatException(record.exc_info)
    return json.dumps(payload)


class JSONFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        record.asctime = self.formatTime(record)
        return _json_formatter(record)


def get_logger(name: str) -> logging.Logger:
    logger = logging.getLogger(name)
    if not logger.handlers:
        handler = logging.StreamHandler()
        handler.setFormatter(JSONFormatter())
        logger.addHandler(handler)
        logger.setLevel(logging.INFO)
    return logger
