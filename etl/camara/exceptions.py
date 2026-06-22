"""Custom exceptions for ETL pipelines."""


class ETLError(Exception):
    """Base ETL exception."""
    pass


class DownloadError(ETLError):
    pass


class ValidationError(ETLError):
    pass


class PersistenceError(ETLError):
    pass
