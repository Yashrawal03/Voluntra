"""
Standardized API envelope responses matching the global exception handler format.
"""

from typing import Generic, TypeVar

from pydantic import BaseModel, ConfigDict, Field

T = TypeVar("T")


class ErrorDetail(BaseModel):
    field: str
    message: str


class ErrorInfo(BaseModel):
    code: str
    message: str
    details: list[ErrorDetail] | list[dict] | None = None


class PaginatedMeta(BaseModel):
    page: int = Field(..., ge=1)
    page_size: int = Field(..., ge=1)
    total_items: int = Field(..., ge=0)
    total_pages: int = Field(..., ge=0)
    has_next: bool
    has_prev: bool


class StandardResponse(BaseModel, Generic[T]):
    """Standard success response wrapper."""

    model_config = ConfigDict(from_attributes=True)

    success: bool = True
    data: T | None = None
    message: str | None = None
    meta: dict | None = None
    error: ErrorInfo | None = None


class PaginatedResponse(BaseModel, Generic[T]):
    """Paginated list response wrapper."""

    model_config = ConfigDict(from_attributes=True)

    success: bool = True
    data: list[T]
    message: str | None = None
    meta: PaginatedMeta
    error: ErrorInfo | None = None
