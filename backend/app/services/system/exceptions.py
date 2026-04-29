class SystemConflictError(Exception):
    """Raised when system management data conflicts with existing records."""


class SystemNotFoundError(Exception):
    """Raised when a referenced system management record does not exist."""
