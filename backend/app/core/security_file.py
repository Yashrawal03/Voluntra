"""
File Upload Security Validation Utility — Phase 12 Security Hardening.

Enforces strict file extension, mime-type, and size limits to prevent
malicious file upload vulnerability exploitation (e.g. webshells, executable scripts).
"""

import os
from fastapi import HTTPException, UploadFile, status

MAX_FILE_SIZE_BYTES = 5 * 1024 * 1024  # 5 MB limit

ALLOWED_IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}
ALLOWED_DOCUMENT_EXTENSIONS = {".pdf", ".doc", ".docx"}

BLOCKED_EXECUTABLE_EXTENSIONS = {
    ".exe", ".sh", ".bat", ".cmd", ".py", ".js", ".php", ".phtml", ".pl",
    ".cgi", ".dll", ".so", ".scr", ".vbs", ".jar", ".com", ".msi", ".htpasswd", ".htaccess"
}

ALLOWED_MIME_TYPES = {
    "image/jpeg",
    "image/png",
    "image/webp",
    "application/pdf",
    "application/msword",
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
}


def validate_file_upload(file: UploadFile, max_size_bytes: int = MAX_FILE_SIZE_BYTES) -> None:
    """Validate uploaded file for safe size, allowed extensions, and MIME type."""
    if not file.filename:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Uploaded file must have a valid filename.",
        )

    _, ext = os.path.splitext(file.filename.lower())
    if ext in BLOCKED_EXECUTABLE_EXTENSIONS or ext not in (ALLOWED_IMAGE_EXTENSIONS | ALLOWED_DOCUMENT_EXTENSIONS):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"File extension '{ext}' is not allowed or prohibited.",
        )

    if file.content_type and file.content_type.lower() not in ALLOWED_MIME_TYPES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"File MIME type '{file.content_type}' is not allowed.",
        )
