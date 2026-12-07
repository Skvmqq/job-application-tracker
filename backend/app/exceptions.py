"""Domain exceptions mapped cleanly to HTTP responses."""


class ValidationError(Exception):
    """Raised when incoming request data fails domain or format validation."""

    def __init__(self, message: str, details: dict | None = None):
        super().__init__(message)
        self.message = message
        self.details = details


class NotFoundError(Exception):
    """Raised when a requested resource does not exist."""

    def __init__(self, message: str = "Resource not found."):
        super().__init__(message)
        self.message = message
