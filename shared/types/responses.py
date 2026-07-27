from typing import Any, Generic, List, Optional, TypeVar

from pydantic import BaseModel, Field

T = TypeVar("T")


class ErrorDetail(BaseModel):
    code: str
    message: str


class ApiResponse(BaseModel, Generic[T]):
    success: bool
    data: Optional[T] = None
    meta: dict = Field(default_factory=dict)
    errors: Optional[List[ErrorDetail]] = None


def success_response(data: Any, meta: Optional[dict] = None) -> dict:
    return {
        "success": True,
        "data": data,
        "meta": meta or {},
        "errors": None,
    }


def error_response(code: str, message: str) -> dict:
    return {
        "success": False,
        "data": None,
        "meta": {},
        "errors": [{"code": code, "message": message}],
    }
