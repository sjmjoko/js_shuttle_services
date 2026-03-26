"""Lambda handler for EventBridge BOOKING_CREATED → send confirmation email + WhatsApp alert."""

from aws_lambda_powertools import Logger, Metrics, Tracer
from aws_lambda_powertools.metrics import MetricUnit
from aws_lambda_powertools.utilities.typing import LambdaContext

from services.notification_service import NotificationService
from services.whatsapp_service import WhatsAppService

logger = Logger()
tracer = Tracer()
metrics = Metrics()

notification = NotificationService()
whatsapp = WhatsAppService()


@logger.inject_lambda_context
@tracer.capture_lambda_handler
@metrics.log_metrics
def handler(event: dict, context: LambdaContext) -> None:
    logger.info("BOOKING_CREATED event received")
    detail = event.get("detail", {})

    # Email confirmation to customer
    try:
        notification.send_booking_confirmation(detail)
        metrics.add_metric(name="ConfirmationEmailSent", unit=MetricUnit.Count, value=1)
    except Exception:
        logger.exception("Failed to send confirmation email")

    # Email alert to owner
    try:
        notification.send_owner_booking_alert(detail)
        metrics.add_metric(name="OwnerAlertSent", unit=MetricUnit.Count, value=1)
    except Exception:
        logger.exception("Failed to send owner email alert")

    # WhatsApp alert to admin
    try:
        whatsapp.send_booking_alert(detail)
        metrics.add_metric(name="WhatsAppAlertSent", unit=MetricUnit.Count, value=1)
    except Exception:
        logger.exception("Failed to send WhatsApp alert")
