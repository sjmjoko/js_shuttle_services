"""HTTP response builder with CORS headers and standard error envelope."""

import json
from datetime import datetime, timezone
from typing import Any, Optional


CORS_HEADERS = {
    "Access-Control-Allow-Origin": "*",
    "Access-Control-Allow-Headers": "Content-Type,Authorization,X-Api-Key",
    "Access-Control-Allow-Methods": "GET,POST,PUT,PATCH,DELETE,OPTIONS",
    "Content-Type": "application/json",
}


def success(body: dict[str, Any], status_code: int = 200) -> dict:
    return {
        "statusCode": status_code,
        "headers": CORS_HEADERS,
        "body": json.dumps(body, default=str),
    }


def created(body: dict[str, Any]) -> dict:
    return success(body, status_code=201)


def no_content() -> dict:
    return {"statusCode": 204, "headers": CORS_HEADERS, "body": ""}


def error(
    status_code: int,
    code: str,
    message: str,
    request_id: str = "",
    details: Optional[Any] = None,
) -> dict:
    envelope: dict[str, Any] = {
        "error": {"code": code, "message": message},
        "requestId": request_id,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }
    if details is not None:
        envelope["error"]["details"] = details
    return {
        "statusCode": status_code,
        "headers": CORS_HEADERS,
        "body": json.dumps(envelope, default=str),
    }


def bad_request(message: str, request_id: str = "", details: Optional[Any] = None) -> dict:
    return error(400, "VALIDATION_ERROR", message, request_id, details)


def not_found(message: str, request_id: str = "") -> dict:
    return error(404, "NOT_FOUND", message, request_id)


def conflict(message: str, request_id: str = "") -> dict:
    return error(409, "CONFLICT", message, request_id)


def unprocessable(message: str, request_id: str = "", details: Optional[Any] = None) -> dict:
    return error(422, "INVALID_STATUS_TRANSITION", message, request_id, details)


def internal_error(request_id: str = "") -> dict:
    return error(500, "INTERNAL_ERROR", "An internal error occurred", request_id)
