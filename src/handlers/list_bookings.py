"""Lambda handler for GET /v1.0/bookings — list bookings."""

import json

from aws_lambda_powertools import Logger, Metrics, Tracer
from aws_lambda_powertools.utilities.typing import LambdaContext

from exceptions.errors import NdeyaError
from services.booking_service import BookingService
from utils import response_builder

logger = Logger()
tracer = Tracer()
metrics = Metrics()

service = BookingService()


@logger.inject_lambda_context
@tracer.capture_lambda_handler
@metrics.log_metrics
def handler(event: dict, context: LambdaContext) -> dict:
    request_id = event.get("requestContext", {}).get("requestId", "")
    try:
        params = event.get("queryStringParameters") or {}
        email = params.get("email")
        status = params.get("status")
        date = params.get("date")
        limit = int(params.get("limit", "20"))
        next_token_str = params.get("nextToken")

        # If authenticated, use the caller's email from Cognito claims
        claims = event.get("requestContext", {}).get("authorizer", {}).get("claims", {})
        caller_email = claims.get("email")

        # Non-admin users can only see their own bookings
        cognito_groups = claims.get("cognito:groups", "")
        is_admin = "admin" in cognito_groups if cognito_groups else False

        if not is_admin and caller_email:
            email = caller_email

        next_token = json.loads(next_token_str) if next_token_str else None

        bookings, last_key = service.list_bookings(
            email=email, status=status, date=date, limit=limit, next_token=next_token
        )

        body = {
            "bookings": [b.model_dump(by_alias=True) for b in bookings],
            "count": len(bookings),
        }
        if last_key:
            body["nextToken"] = json.dumps(last_key)

        return response_builder.success(body)

    except NdeyaError as e:
        return response_builder.error(e.status_code, e.code, e.message, request_id)
    except Exception:
        logger.exception("Unhandled error in list_bookings")
        return response_builder.internal_error(request_id)
