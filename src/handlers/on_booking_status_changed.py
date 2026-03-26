"""Lambda handler for EventBridge BOOKING_STATUS_CHANGED → send status email."""

from aws_lambda_powertools import Logger, Metrics, Tracer
from aws_lambda_powertools.metrics import MetricUnit
from aws_lambda_powertools.utilities.typing import LambdaContext

from services.notification_service import NotificationService

logger = Logger()
tracer = Tracer()
metrics = Metrics()

notification = NotificationService()


@logger.inject_lambda_context
@tracer.capture_lambda_handler
@metrics.log_metrics
def handler(event: dict, context: LambdaContext) -> None:
    logger.info("BOOKING_STATUS_CHANGED event received")
    try:
        detail = event.get("detail", {})
        notification.send_status_update(detail)
        metrics.add_metric(name="StatusEmailSent", unit=MetricUnit.Count, value=1)
    except Exception:
        logger.exception("Failed to process BOOKING_STATUS_CHANGED event")
