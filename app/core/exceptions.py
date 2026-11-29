class DomainError(Exception):
    """Base class for expected business errors."""
    ...

class NotFoundError(DomainError):
    """Requested entity does not exist."""
    ...

class ConflictError(DomainError):
    """Operation conflicts with the current state."""
    ...

class InvalidTransitionError(ConflictError):
    """Order status transition is not allowed."""
    ...

class AuthenticationError(DomainError):
    """Credentials or token are invalid."""
    ...

class ForbiddenError(DomainError):
    """Authenticated user lacks permission."""
    ...


class ServiceUnavailableError(DomainError):
    """Required external service is unavailable."""
    ...