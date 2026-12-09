"""
Authentication API endpoints.
"""

from typing import Annotated, Any

import httpx
from fastapi import APIRouter, Depends, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, get_db
from app.core.config import settings
from app.core.exceptions import (
    AuthenticationError,
    EmailAlreadyExistsError,
    EmailNotVerifiedError,
    InvalidCredentialsError,
    TokenInvalidError,
    UserNotFoundError,
)
from app.core.security import (
    create_access_token,
    create_refresh_token,
    create_verification_token,
    decode_token,
    get_password_hash,
    verify_password,
)
from app.models.user import User
from app.schemas.auth import (
    GoogleAuthRequest,
    RefreshTokenRequest,
    ResendVerificationRequest,
    TokenResponse,
    UserLogin,
    UserRegister,
    VerifyEmailRequest,
)
from app.schemas.common import StandardResponse
from app.schemas.user import UserRead
from app.services.email import EmailService

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post(
    "/register",
    response_model=StandardResponse[UserRead],
    status_code=status.HTTP_201_CREATED,
)
async def register_user(
    payload: UserRegister,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> StandardResponse[UserRead]:
    """Register a new volunteer or organizer account."""
    existing = await db.execute(select(User).where(User.email == payload.email.lower()))
    if existing.scalar_one_or_none():
        raise EmailAlreadyExistsError()

    user = User(
        email=payload.email.lower(),
        hashed_password=get_password_hash(payload.password),
        full_name=payload.full_name,
        phone=payload.phone,
        role=payload.role,
    )
    db.add(user)
    await db.flush()
    await db.refresh(user)

    verification_token = create_verification_token(email=user.email)
    await EmailService.send_verification_email(user.email, verification_token)

    return StandardResponse(
        success=True,
        data=UserRead.model_validate(user),
        message="Account created successfully. Please check your email to verify your account.",
    )


@router.post("/login", response_model=StandardResponse[TokenResponse])
async def login_user(
    payload: UserLogin,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> StandardResponse[TokenResponse]:
    """Authenticate with email and password to receive JWT tokens."""
    from datetime import datetime, timezone

    result = await db.execute(select(User).where(User.email == payload.email.lower()))
    user = result.scalar_one_or_none()

    if not user or not verify_password(payload.password, user.hashed_password):
        raise InvalidCredentialsError()

    if settings.REQUIRE_EMAIL_VERIFICATION_LOGIN and not user.is_verified:
        raise EmailNotVerifiedError()

    # Record last login time
    user.last_login = datetime.now(timezone.utc)
    await db.flush()

    access_token = create_access_token(subject=user.id, claims={"role": user.role})
    refresh_token = create_refresh_token(subject=user.id)

    return StandardResponse(
        success=True,
        data=TokenResponse(
            access_token=access_token,
            refresh_token=refresh_token,
            expires_in=settings.JWT_ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        ),
        message="Login successful.",
    )


@router.post("/swagger-login", include_in_schema=False)
async def swagger_login(
    form_data: Annotated[OAuth2PasswordRequestForm, Depends()],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> Any:
    """Dedicated login for Swagger UI OAuth2 password flow."""
    payload = UserLogin(email=form_data.username, password=form_data.password)
    response = await login_user(payload=payload, db=db)
    return {
        "access_token": response.data.access_token,
        "token_type": "bearer",
    }


@router.post("/refresh", response_model=StandardResponse[TokenResponse])
async def refresh_access_token(
    payload: RefreshTokenRequest,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> StandardResponse[TokenResponse]:
    """Exchange a valid refresh token for a new access token."""
    decoded = decode_token(payload.refresh_token)
    if decoded.get("type") != "refresh":
        raise TokenInvalidError()

    user_id = decoded.get("sub")
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()

    if not user or not user.is_active:
        raise TokenInvalidError()

    access_token = create_access_token(subject=user.id, claims={"role": user.role})
    new_refresh_token = create_refresh_token(subject=user.id)

    return StandardResponse(
        success=True,
        data=TokenResponse(
            access_token=access_token,
            refresh_token=new_refresh_token,
            expires_in=settings.JWT_ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        ),
        message="Token refreshed successfully.",
    )


@router.get("/me", response_model=StandardResponse[UserRead])
async def get_me(
    current_user: Annotated[User, Depends(get_current_user)],
) -> StandardResponse[UserRead]:
    """Retrieve details of currently authenticated user."""
    return StandardResponse(
        success=True,
        data=UserRead.model_validate(current_user),
    )


@router.post(
    "/verify-email",
    response_model=StandardResponse[None],
    status_code=status.HTTP_200_OK,
)
async def verify_email(
    payload: VerifyEmailRequest,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> StandardResponse[None]:
    """Verify user's email address using the token sent via email."""
    decoded = decode_token(payload.token)
    if decoded.get("type") != "verification":
        raise TokenInvalidError()

    email = decoded.get("sub")
    if not email:
        raise TokenInvalidError()

    result = await db.execute(select(User).where(User.email == email.lower()))
    user = result.scalar_one_or_none()

    if not user:
        raise UserNotFoundError()

    if user.is_verified:
        return StandardResponse(
            success=True,
            data=None,
            message="Email is already verified.",
        )

    user.is_verified = True
    await db.commit()

    return StandardResponse(
        success=True,
        data=None,
        message="Email successfully verified.",
    )


@router.post(
    "/resend-verification",
    response_model=StandardResponse[None],
    status_code=status.HTTP_200_OK,
)
async def resend_verification_email(
    payload: ResendVerificationRequest,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> StandardResponse[None]:
    """Resend email verification link to user."""
    result = await db.execute(select(User).where(User.email == payload.email.lower()))
    user = result.scalar_one_or_none()

    if user and not user.is_verified:
        verification_token = create_verification_token(user.email)
        await EmailService.send_verification_email(user.email, verification_token)

    return StandardResponse(
        success=True,
        data=None,
        message="If an unverified account with this email exists, a verification link has been sent.",
    )


@router.post("/google", response_model=StandardResponse[TokenResponse])
async def google_auth(
    payload: GoogleAuthRequest,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> StandardResponse[TokenResponse]:
    """Authenticate or register user via Google OAuth code."""
    token_url = "https://oauth2.googleapis.com/token"
    token_data = {
        "client_id": settings.GOOGLE_CLIENT_ID,
        "client_secret": settings.GOOGLE_CLIENT_SECRET,
        "code": payload.code,
        "grant_type": "authorization_code",
        "redirect_uri": payload.redirect_uri,
    }

    async with httpx.AsyncClient() as client:
        token_res = await client.post(token_url, data=token_data)
        if token_res.status_code != 200:
            raise AuthenticationError("Failed to authenticate with Google.")

        access_token = token_res.json().get("access_token")

        user_info_res = await client.get(
            "https://www.googleapis.com/oauth2/v1/userinfo",
            headers={"Authorization": f"Bearer {access_token}"}
        )
        if user_info_res.status_code != 200:
            raise AuthenticationError("Failed to fetch user info from Google.")

        user_info = user_info_res.json()

    email = user_info.get("email")
    if not email:
        raise AuthenticationError("Google account does not have an email.")

    result = await db.execute(select(User).where(User.email == email.lower()))
    user = result.scalar_one_or_none()

    if not user:
        user = User(
            email=email.lower(),
            hashed_password=get_password_hash("google-oauth-placeholder"),
            full_name=user_info.get("name", "Google User"),
            is_verified=user_info.get("verified_email", False),
            role="volunteer",
        )
        db.add(user)
        await db.flush()
        await db.refresh(user)

    app_access_token = create_access_token(subject=user.id, claims={"role": user.role})
    app_refresh_token = create_refresh_token(subject=user.id)

    return StandardResponse(
        success=True,
        data=TokenResponse(
            access_token=app_access_token,
            refresh_token=app_refresh_token,
            expires_in=settings.JWT_ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        ),
        message="Google authentication successful.",
    )
