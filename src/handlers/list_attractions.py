"""Lambda handler for GET /v1.0/attractions — list attractions."""

import json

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
        params = event.get("queryStringParameters") or {}
        region = params.get("region")
        category = params.get("category")
        limit = int(params.get("limit", "100"))
        next_token_str = params.get("nextToken")

        next_token = json.loads(next_token_str) if next_token_str else None

        attractions, last_key = service.list_attractions(
            region=region, category=category, limit=limit, next_token=next_token
        )

        body = {
            "attractions": [a.model_dump(by_alias=True) for a in attractions],
            "count": len(attractions),
        }
        if last_key:
            body["nextToken"] = json.dumps(last_key)

        return response_builder.success(body)

    except NdeyaError as e:
        return response_builder.error(e.status_code, e.code, e.message, request_id)
    except Exception:
        logger.exception("Unhandled error in list_attractions")
        return response_builder.internal_error(request_id)
