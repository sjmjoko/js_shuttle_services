"""Lambda handler for POST /v1.0/availability/check — check vehicle availability."""

import json

from aws_lambda_powertools import Logger, Metrics, Tracer
from aws_lambda_powertools.utilities.typing import LambdaContext
from pydantic import ValidationError as PydanticValidationError

from exceptions.errors import NdeyaError
from models.availability import AvailabilityCheckRequest
from services.availability_service import AvailabilityService
from utils import response_builder

logger = Logger()
tracer = Tracer()
metrics = Metrics()

service = AvailabilityService()


@logger.inject_lambda_context
@tracer.capture_lambda_handler
@metrics.log_metrics
def handler(event: dict, context: LambdaContext) -> dict:
    request_id = event.get("requestContext", {}).get("requestId", "")
    try:
        body = json.loads(event.get("body") or "{}")
        request = AvailabilityCheckRequest(**body)

        result = service.check_availability(request)
        return response_builder.success(result.model_dump(by_alias=True))

    except PydanticValidationError as e:
        return response_builder.bad_request("Request validation failed", request_id, details=e.errors())
    except NdeyaError as e:
        return response_builder.error(e.status_code, e.code, e.message, request_id)
    except Exception:
        logger.exception("Unhandled error in check_availability")
        return response_builder.internal_error(request_id)
