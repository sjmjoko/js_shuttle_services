"""Lambda handler for PATCH /v1.0/bookings/{bookingId}/status — update status (admin)."""

import json

from aws_lambda_powertools import Logger, Metrics, Tracer
from aws_lambda_powertools.metrics import MetricUnit
from aws_lambda_powertools.utilities.typing import LambdaContext
from pydantic import ValidationError as PydanticValidationError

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
        booking_id = event["pathParameters"]["bookingId"]
        body = json.loads(event.get("body") or "{}")
        new_status = body.get("status")

        if not new_status:
            return response_builder.bad_request("'status' field is required", request_id)

        booking = service.update_status(booking_id, new_status)
        metrics.add_metric(name="BookingStatusUpdated", unit=MetricUnit.Count, value=1)

        return response_builder.success(booking.model_dump(by_alias=True))

    except NdeyaError as e:
        return response_builder.error(e.status_code, e.code, e.message, request_id)
    except Exception:
        logger.exception("Unhandled error in update_booking_status")
        return response_builder.internal_error(request_id)
