"""Lambda handler for GET /v1.0/attractions/{attractionId} — get single attraction."""

from aws_lambda_powertools import Logger, Metrics, Tracer
from aws_lambda_powertools.utilities.typing import LambdaContext

from exceptions.errors import NdeyaError
from services.attraction_service import AttractionService
from utils import response_builder

logger = Logger()
tracer = Tracer()
metrics = Metrics()

service = AttractionService()


@logger.inject_lambda_context
@tracer.capture_lambda_handler
@metrics.log_metrics
def handler(event: dict, context: LambdaContext) -> dict:
    request_id = event.get("requestContext", {}).get("requestId", "")
    try:
        attraction_id = event["pathParameters"]["attractionId"]
        attraction = service.get_attraction(attraction_id)
        return response_builder.success(attraction.model_dump(by_alias=True))

    except NdeyaError as e:
        return response_builder.error(e.status_code, e.code, e.message, request_id)
    except Exception:
        logger.exception("Unhandled error in get_attraction")
        return response_builder.internal_error(request_id)
