class MonitorNotFoundError(Exception):
    """Raised when a monitoring-domain entity cannot be found."""


class MonitorConflictError(Exception):
    """Raised when a create or update request violates a business uniqueness rule."""
