"""
Production-ready Email service with support for SMTP, Brevo API, Resend API,
HTML email rendering, end-to-end tracing, and fail-fast exception handling.
"""

import asyncio
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
import smtplib
import structlog
import httpx

from app.core.config import settings
from app.core.exceptions import EmailServiceError

logger = structlog.get_logger(__name__)


class EmailService:
    @staticmethod
    def _build_verification_html(email: str, link: str) -> str:
        """Render a production-ready HTML verification email template."""
        return f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Verify Your Voluntra Account</title>
</head>
<body style="margin: 0; padding: 0; background-color: #f8faff; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif; color: #1e293b;">
    <table border="0" cellpadding="0" cellspacing="0" width="100%" style="table-layout: fixed;">
        <tr>
            <td align="center" style="padding: 40px 10px;">
                <table border="0" cellpadding="0" cellspacing="0" width="100%" style="max-width: 580px; background-color: #ffffff; border-radius: 16px; overflow: hidden; box-shadow: 0 10px 25px -5px rgba(0, 0, 0, 0.05);">
                    <!-- Header -->
                    <tr>
                        <td align="center" style="padding: 36px 20px; background: linear-gradient(135deg, #4f46e5 0%, #7c3aed 100%);">
                            <h1 style="margin: 0; color: #ffffff; font-size: 26px; font-weight: 800; letter-spacing: -0.5px;">Voluntra</h1>
                            <p style="margin: 6px 0 0 0; color: #e0e7ff; font-size: 13px; font-weight: 500;">AI-Powered Volunteer Management Platform</p>
                        </td>
                    </tr>
                    
                    <!-- Content -->
                    <tr>
                        <td style="padding: 36px 32px;">
                            <h2 style="margin: 0 0 16px 0; color: #0f172a; font-size: 20px; font-weight: 700;">Welcome to Voluntra!</h2>
                            <p style="margin: 0 0 20px 0; color: #475569; font-size: 15px; line-height: 1.6;">
                                Thank you for joining Voluntra. To complete your registration and activate your account for email <strong>{email}</strong>, please verify your email address.
                            </p>
                            
                            <!-- Call to Action Button -->
                            <table border="0" cellpadding="0" cellspacing="0" width="100%" style="margin: 28px 0;">
                                <tr>
                                    <td align="center">
                                        <a href="{link}" target="_blank" style="display: inline-block; padding: 14px 32px; background-color: #4f46e5; color: #ffffff; text-decoration: none; font-size: 15px; font-weight: 600; border-radius: 10px; box-shadow: 0 4px 12px rgba(79, 70, 229, 0.3);">
                                            Verify Email Address
                                        </a>
                                    </td>
                                </tr>
                            </table>

                            <p style="margin: 20px 0 8px 0; color: #64748b; font-size: 13px;">
                                Or copy and paste this link into your browser:
                            </p>
                            <div style="background-color: #f1f5f9; padding: 12px; border-radius: 8px; word-break: break-all; font-size: 12px; color: #4f46e5; font-family: monospace;">
                                {link}
                            </div>

                            <div style="margin-top: 32px; padding-top: 20px; border-top: 1px solid #e2e8f0; color: #94a3b8; font-size: 12px; line-height: 1.5;">
                                <p style="margin: 0 0 4px 0;">⏱️ This verification link will expire in <strong>24 hours</strong>.</p>
                                <p style="margin: 0;">If you did not create a Voluntra account, you can safely ignore this email.</p>
                            </div>
                        </td>
                    </tr>
                    
                    <!-- Footer -->
                    <tr>
                        <td align="center" style="padding: 20px; background-color: #f8fafc; color: #94a3b8; font-size: 12px;">
                            © {settings.APP_NAME} Platform Inc. All rights reserved.
                        </td>
                    </tr>
                </table>
            </td>
        </tr>
    </table>
</body>
</html>"""

    @classmethod
    async def send_verification_email(cls, email: str, token: str) -> None:
        """
        Send a verification email with full logging and strict exception raising.
        Will attempt SMTP, Brevo, or Resend depending on configuration.
        Does NOT swallow exceptions if provider is configured and fails.
        """
        verification_link = f"http://localhost:3000/verify-email?token={token}"
        subject = "Verify your Voluntra Account"
        html_content = cls._build_verification_html(email, verification_link)

        logger.info(
            "email_service.send_verification_email_started",
            email=email,
            verification_link=verification_link,
            smtp_configured=bool(settings.SMTP_HOST),
            brevo_configured=bool(settings.BREVO_API_KEY),
            resend_configured=bool(settings.RESEND_API_KEY),
        )

        provider_attempted = False

        # 1. Try sending via SMTP if SMTP_HOST is configured
        if settings.SMTP_HOST:
            provider_attempted = True
            logger.info("email_service.attempting_smtp", host=settings.SMTP_HOST, port=settings.SMTP_PORT, email=email)
            try:
                await cls._send_via_smtp(
                    to_email=email,
                    subject=subject,
                    html_content=html_content,
                )
                logger.info("email_service.smtp_delivered_successfully", to_email=email)
                return
            except Exception as err:
                logger.exception("email_service.smtp_delivery_failed", to_email=email, error=str(err))
                raise EmailServiceError(f"Failed to deliver verification email via SMTP ({settings.SMTP_HOST}): {str(err)}") from err

        # 2. Try sending via Brevo API if BREVO_API_KEY is configured
        if settings.BREVO_API_KEY:
            provider_attempted = True
            logger.info("email_service.attempting_brevo_api", email=email)
            try:
                await cls._send_via_brevo_api(
                    to_email=email,
                    subject=subject,
                    html_content=html_content,
                )
                logger.info("email_service.brevo_delivered_successfully", to_email=email)
                return
            except Exception as err:
                logger.exception("email_service.brevo_delivery_failed", to_email=email, error=str(err))
                raise EmailServiceError(f"Failed to deliver verification email via Brevo API: {str(err)}") from err

        # 3. Try sending via Resend API if RESEND_API_KEY is configured
        if settings.RESEND_API_KEY:
            provider_attempted = True
            logger.info("email_service.attempting_resend_api", email=email)
            try:
                await cls._send_via_resend_api(
                    to_email=email,
                    subject=subject,
                    html_content=html_content,
                )
                logger.info("email_service.resend_delivered_successfully", to_email=email)
                return
            except Exception as err:
                logger.exception("email_service.resend_delivery_failed", to_email=email, error=str(err))
                raise EmailServiceError(f"Failed to deliver verification email via Resend API: {str(err)}") from err

        # 4. If no provider configured
        if settings.STRICT_EMAIL_DELIVERY or settings.is_production:
            logger.error("email_service.no_provider_configured_error", email=email)
            raise EmailServiceError(
                "No email provider (SMTP_HOST, BREVO_API_KEY, or RESEND_API_KEY) is configured in environment settings."
            )

        # Local development fallback when STRICT_EMAIL_DELIVERY=False
        logger.warning(
            "email_service.dev_simulated_delivery",
            email=email,
            note="No SMTP/API credentials in .env. Email link printed for local testing.",
            verification_url=verification_link,
        )

    @classmethod
    async def _send_via_smtp(cls, to_email: str, subject: str, html_content: str) -> None:
        """Send email asynchronously using standard SMTP via thread pool."""
        def sync_send():
            msg = MIMEMultipart("alternative")
            msg["Subject"] = subject
            msg["From"] = f"{settings.SMTP_FROM_NAME} <{settings.SMTP_FROM_EMAIL}>"
            msg["To"] = to_email

            part = MIMEText(html_content, "html")
            msg.attach(part)

            if settings.SMTP_SSL:
                server = smtplib.SMTP_SSL(settings.SMTP_HOST, settings.SMTP_PORT, timeout=12)
            else:
                server = smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT, timeout=12)

            try:
                if settings.SMTP_TLS and not settings.SMTP_SSL:
                    server.starttls()
                if settings.SMTP_USER and settings.SMTP_PASSWORD:
                    server.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
                server.sendmail(settings.SMTP_FROM_EMAIL, [to_email], msg.as_string())
            finally:
                try:
                    server.quit()
                except Exception:
                    pass

        await asyncio.to_thread(sync_send)

    @classmethod
    async def _send_via_brevo_api(cls, to_email: str, subject: str, html_content: str) -> None:
        """Send email via Brevo HTTP REST API v3."""
        async with httpx.AsyncClient(timeout=10.0) as client:
            res = await client.post(
                "https://api.brevo.com/v3/smtp/email",
                headers={
                    "api-key": settings.BREVO_API_KEY,
                    "Content-Type": "application/json",
                    "Accept": "application/json",
                },
                json={
                    "sender": {
                        "name": settings.SMTP_FROM_NAME,
                        "email": settings.SMTP_FROM_EMAIL,
                    },
                    "to": [{"email": to_email}],
                    "subject": subject,
                    "htmlContent": html_content,
                },
            )
            if res.status_code not in (200, 201):
                logger.error("email_service.brevo_api_error_response", status_code=res.status_code, body=res.text)
                raise RuntimeError(f"Brevo API error ({res.status_code}): {res.text}")

    @classmethod
    async def _send_via_resend_api(cls, to_email: str, subject: str, html_content: str) -> None:
        """Send email via Resend HTTP REST API."""
        async with httpx.AsyncClient(timeout=10.0) as client:
            res = await client.post(
                "https://api.resend.com/emails",
                headers={
                    "Authorization": f"Bearer {settings.RESEND_API_KEY}",
                    "Content-Type": "application/json",
                },
                json={
                    "from": f"{settings.RESEND_FROM_NAME} <{settings.RESEND_FROM_EMAIL}>",
                    "to": [to_email],
                    "subject": subject,
                    "html": html_content,
                },
            )
            if res.status_code not in (200, 201):
                logger.error("email_service.resend_api_error_response", status_code=res.status_code, body=res.text)
                raise RuntimeError(f"Resend API error ({res.status_code}): {res.text}")
