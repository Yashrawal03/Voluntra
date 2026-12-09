"""
Custom exception hierarchy for Voluntra.
Every exception maps to a specific HTTP status and error code.
Services raise these — the global handler converts them to HTTP responses.
"""


class VoluntraBaseException(Exception):
    """Root exception for all Voluntra application errors."""

    def __init__(self, message: str, code: str = "APPLICATION_ERROR") -> None:
        self.message = message
        self.code = code
        super().__init__(message)


# ── Authentication & Authorization ─────────────────────────────────────────

class AuthenticationError(VoluntraBaseException):
    """Raised when a user cannot be authenticated."""

    def __init__(self, message: str = "Authentication failed.", code: str = "AUTH_ERROR") -> None:
        super().__init__(message, code)


class TokenExpiredError(AuthenticationError):
    def __init__(self) -> None:
        super().__init__("Your session has expired. Please log in again.", "TOKEN_EXPIRED")


class TokenInvalidError(AuthenticationError):
    def __init__(self) -> None:
        super().__init__("Invalid or malformed token.", "TOKEN_INVALID")


class TokenMissingError(AuthenticationError):
    def __init__(self) -> None:
        super().__init__("Authentication token is required.", "TOKEN_MISSING")


class InvalidCredentialsError(AuthenticationError):
    def __init__(self) -> None:
        super().__init__("Invalid email or password.", "INVALID_CREDENTIALS")


class AuthorizationError(VoluntraBaseException):
    """Raised when an authenticated user lacks permission."""

    def __init__(self, message: str = "You do not have permission to perform this action.", code: str = "INSUFFICIENT_PERMISSIONS") -> None:
        super().__init__(message, code)


class ResourceOwnershipError(AuthorizationError):
    def __init__(self) -> None:
        super().__init__("You do not own this resource.", "RESOURCE_OWNERSHIP_REQUIRED")


class AdminAccessDeniedError(AuthorizationError):
    """Raised when a non-admin user attempts to use the admin login endpoint."""

    def __init__(self) -> None:
        super().__init__(
            "Access denied. Admin credentials required.", "ADMIN_ACCESS_DENIED"
        )


# ── Not Found ──────────────────────────────────────────────────────────────

class ResourceNotFoundError(VoluntraBaseException):
    """Raised when a requested resource does not exist or is soft-deleted."""

    def __init__(self, resource: str = "Resource", resource_id: str | None = None) -> None:
        msg = f"{resource} not found."
        code = f"{resource.upper().replace(' ', '_')}_NOT_FOUND"
        super().__init__(msg, code)


class UserNotFoundError(ResourceNotFoundError):
    def __init__(self) -> None:
        super().__init__("User")


class EventNotFoundError(ResourceNotFoundError):
    def __init__(self) -> None:
        super().__init__("Event")


class ApplicationNotFoundError(ResourceNotFoundError):
    def __init__(self) -> None:
        super().__init__("Application")


class CertificateNotFoundError(ResourceNotFoundError):
    def __init__(self) -> None:
        super().__init__("Certificate")


# ── Conflict ───────────────────────────────────────────────────────────────

class ConflictError(VoluntraBaseException):
    """Raised when an operation violates a uniqueness or state constraint."""

    def __init__(self, message: str, code: str = "CONFLICT") -> None:
        super().__init__(message, code)


class EmailAlreadyExistsError(ConflictError):
    def __init__(self) -> None:
        super().__init__("An account with this email already exists.", "EMAIL_ALREADY_EXISTS")


class DuplicateApplicationError(ConflictError):
    def __init__(self) -> None:
        super().__init__("You have already applied for this role.", "APPLICATION_DUPLICATE")


class RoleSlotsFullError(ConflictError):
    def __init__(self) -> None:
        super().__init__("This role has no available slots.", "ROLE_SLOTS_FULL")


class InvalidOperationError(ConflictError):
    """Raised when an admin action violates a business rule (e.g. self-deactivate)."""

    def __init__(self, message: str) -> None:
        super().__init__(message, "INVALID_OPERATION")


# ── Business Rule Violations ───────────────────────────────────────────────

class BusinessRuleError(VoluntraBaseException):
    """Raised when a business rule prevents an operation."""

    def __init__(self, message: str, code: str = "BUSINESS_RULE_VIOLATION") -> None:
        super().__init__(message, code)


class ApplicationDeadlinePassedError(BusinessRuleError):
    def __init__(self) -> None:
        super().__init__("The application deadline for this event has passed.", "APPLICATION_DEADLINE_PASSED")


class EventNotActiveError(BusinessRuleError):
    def __init__(self) -> None:
        super().__init__("This event is not accepting applications.", "EVENT_NOT_ACTIVE")


class OrganizerNotVerifiedError(BusinessRuleError):
    def __init__(self) -> None:
        super().__init__("Your organizer account must be verified before creating events.", "ORGANIZER_NOT_VERIFIED")


class InsufficientTrustScoreError(BusinessRuleError):
    def __init__(self, required: float) -> None:
        super().__init__(f"This event requires a minimum trust score of {required}.", "TRUST_SCORE_INSUFFICIENT")


class EmailNotVerifiedError(BusinessRuleError):
    def __init__(self) -> None:
        super().__init__("Please verify your email address before continuing.", "EMAIL_NOT_VERIFIED")


# ── External Service Errors ────────────────────────────────────────────────

class ExternalServiceError(VoluntraBaseException):
    """Raised when an external service call fails."""

    def __init__(self, service: str, message: str | None = None) -> None:
        msg = message or f"{service} is currently unavailable. Please try again."
        code = f"{service.upper().replace(' ', '_')}_UNAVAILABLE"
        super().__init__(msg, code)


class StorageServiceError(ExternalServiceError):
    def __init__(self) -> None:
        super().__init__("Storage")


class EmailServiceError(ExternalServiceError):
    def __init__(self, message: str | None = None) -> None:
        super().__init__("Email", message=message)


class AIServiceError(ExternalServiceError):
    def __init__(self) -> None:
        super().__init__("AI")


# ── Rate Limiting ──────────────────────────────────────────────────────────

class RateLimitExceededError(VoluntraBaseException):
    def __init__(self) -> None:
        super().__init__("Too many requests. Please slow down.", "RATE_LIMIT_EXCEEDED")
