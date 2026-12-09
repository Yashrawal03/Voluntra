"""
Global exception handlers — maps custom exceptions to standardized HTTP responses.
Registered once in app factory. Never add try/except to route handlers for these.
"""

import structlog
from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy.exc import IntegrityError

from app.core.exceptions import (
    AIServiceError,
    ApplicationDeadlinePassedError,
    AuthenticationError,
    AuthorizationError,
    BusinessRuleError,
    ConflictError,
    DuplicateApplicationError,
    EmailAlreadyExistsError,
    EmailNotVerifiedError,
    EmailServiceError,
    ExternalServiceError,
    InsufficientTrustScoreError,
    OrganizerNotVerifiedError,
    RateLimitExceededError,
    ResourceNotFoundError,
    ResourceOwnershipError,
    RoleSlotsFullError,
    StorageServiceError,
    TokenExpiredError,
    TokenInvalidError,
    TokenMissingError,
    VoluntraBaseException,
)

logger = structlog.get_logger(__name__)


def _error_response(
    status_code: int,
    code: str,
    message: str,
    details: list[dict] | None = None,
) -> JSONResponse:
    return JSONResponse(
        status_code=status_code,
        content={
            "success": False,
            "data": None,
            "message": None,
            "meta": None,
            "error": {
                "code": code,
                "message": message,
                "details": details,
            },
        },
    )


def register_exception_handlers(app: FastAPI) -> None:
    """Register all global exception handlers on the FastAPI instance."""

    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(
        request: Request, exc: RequestValidationError
    ) -> JSONResponse:
        details = [
            {
                "field": " → ".join(str(loc) for loc in error["loc"] if loc != "body"),
                "message": error["msg"],
            }
            for error in exc.errors()
        ]
        return _error_response(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            code="VALIDATION_ERROR",
            message="Request contains invalid fields.",
            details=details,
        )

    @app.exception_handler(TokenExpiredError)
    async def token_expired_handler(request: Request, exc: TokenExpiredError) -> JSONResponse:
        return _error_response(status.HTTP_401_UNAUTHORIZED, exc.code, exc.message)

    @app.exception_handler(TokenInvalidError)
    async def token_invalid_handler(request: Request, exc: TokenInvalidError) -> JSONResponse:
        return _error_response(status.HTTP_401_UNAUTHORIZED, exc.code, exc.message)

    @app.exception_handler(TokenMissingError)
    async def token_missing_handler(request: Request, exc: TokenMissingError) -> JSONResponse:
        return _error_response(status.HTTP_401_UNAUTHORIZED, exc.code, exc.message)

    @app.exception_handler(AuthenticationError)
    async def auth_error_handler(request: Request, exc: AuthenticationError) -> JSONResponse:
        return _error_response(status.HTTP_401_UNAUTHORIZED, exc.code, exc.message)

    @app.exception_handler(ResourceOwnershipError)
    async def ownership_error_handler(request: Request, exc: ResourceOwnershipError) -> JSONResponse:
        return _error_response(status.HTTP_403_FORBIDDEN, exc.code, exc.message)

    @app.exception_handler(AuthorizationError)
    async def authorization_error_handler(request: Request, exc: AuthorizationError) -> JSONResponse:
        return _error_response(status.HTTP_403_FORBIDDEN, exc.code, exc.message)

    @app.exception_handler(ResourceNotFoundError)
    async def not_found_handler(request: Request, exc: ResourceNotFoundError) -> JSONResponse:
        return _error_response(status.HTTP_404_NOT_FOUND, exc.code, exc.message)

    @app.exception_handler(EmailAlreadyExistsError)
    async def email_exists_handler(request: Request, exc: EmailAlreadyExistsError) -> JSONResponse:
        return _error_response(status.HTTP_409_CONFLICT, exc.code, exc.message)

    @app.exception_handler(DuplicateApplicationError)
    async def dup_app_handler(request: Request, exc: DuplicateApplicationError) -> JSONResponse:
        return _error_response(status.HTTP_409_CONFLICT, exc.code, exc.message)

    @app.exception_handler(RoleSlotsFullError)
    async def slots_full_handler(request: Request, exc: RoleSlotsFullError) -> JSONResponse:
        return _error_response(status.HTTP_409_CONFLICT, exc.code, exc.message)

    @app.exception_handler(ConflictError)
    async def conflict_handler(request: Request, exc: ConflictError) -> JSONResponse:
        return _error_response(status.HTTP_409_CONFLICT, exc.code, exc.message)

    @app.exception_handler(ApplicationDeadlinePassedError)
    async def deadline_handler(request: Request, exc: ApplicationDeadlinePassedError) -> JSONResponse:
        return _error_response(status.HTTP_400_BAD_REQUEST, exc.code, exc.message)

    @app.exception_handler(OrganizerNotVerifiedError)
    async def org_not_verified_handler(request: Request, exc: OrganizerNotVerifiedError) -> JSONResponse:
        return _error_response(status.HTTP_403_FORBIDDEN, exc.code, exc.message)

    @app.exception_handler(EmailNotVerifiedError)
    async def email_not_verified_handler(request: Request, exc: EmailNotVerifiedError) -> JSONResponse:
        return _error_response(status.HTTP_403_FORBIDDEN, exc.code, exc.message)

    @app.exception_handler(InsufficientTrustScoreError)
    async def trust_score_handler(request: Request, exc: InsufficientTrustScoreError) -> JSONResponse:
        return _error_response(status.HTTP_403_FORBIDDEN, exc.code, exc.message)

    @app.exception_handler(BusinessRuleError)
    async def business_rule_handler(request: Request, exc: BusinessRuleError) -> JSONResponse:
        return _error_response(status.HTTP_400_BAD_REQUEST, exc.code, exc.message)

    @app.exception_handler(RateLimitExceededError)
    async def rate_limit_handler(request: Request, exc: RateLimitExceededError) -> JSONResponse:
        return _error_response(status.HTTP_429_TOO_MANY_REQUESTS, exc.code, exc.message)

    @app.exception_handler(StorageServiceError)
    async def storage_handler(request: Request, exc: StorageServiceError) -> JSONResponse:
        logger.error("storage_service_error", error=exc.message)
        return _error_response(status.HTTP_503_SERVICE_UNAVAILABLE, exc.code, exc.message)

    @app.exception_handler(EmailServiceError)
    async def email_service_handler(request: Request, exc: EmailServiceError) -> JSONResponse:
        logger.error("email_service_error", error=exc.message)
        return _error_response(status.HTTP_503_SERVICE_UNAVAILABLE, exc.code, exc.message)

    @app.exception_handler(AIServiceError)
    async def ai_service_handler(request: Request, exc: AIServiceError) -> JSONResponse:
        logger.warning("ai_service_unavailable", error=exc.message)
        return _error_response(status.HTTP_503_SERVICE_UNAVAILABLE, exc.code, exc.message)

    @app.exception_handler(ExternalServiceError)
    async def external_service_handler(request: Request, exc: ExternalServiceError) -> JSONResponse:
        logger.error("external_service_error", code=exc.code, error=exc.message)
        return _error_response(status.HTTP_503_SERVICE_UNAVAILABLE, exc.code, exc.message)

    @app.exception_handler(IntegrityError)
    async def integrity_error_handler(request: Request, exc: IntegrityError) -> JSONResponse:
        logger.warning("database_integrity_error", error=str(exc.orig))
        return _error_response(
            status.HTTP_409_CONFLICT,
            "DATA_CONFLICT",
            "A data conflict occurred. The resource may already exist.",
        )

    @app.exception_handler(VoluntraBaseException)
    async def base_exception_handler(request: Request, exc: VoluntraBaseException) -> JSONResponse:
        logger.warning("application_error", code=exc.code, error=exc.message)
        return _error_response(status.HTTP_400_BAD_REQUEST, exc.code, exc.message)

    @app.exception_handler(Exception)
    async def unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
        logger.exception("unhandled_exception", error=str(exc), exc_info=exc)
        return _error_response(
            status.HTTP_500_INTERNAL_SERVER_ERROR,
            "INTERNAL_ERROR",
            "Something went wrong on our end. Please try again.",
        )
