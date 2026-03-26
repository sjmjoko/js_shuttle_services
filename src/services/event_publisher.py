"""EventBridge fire-and-forget event publisher."""

from __future__ import annotations

import json
import os
from typing import Any

import boto3
from aws_lambda_powertools import Logger

logger = Logger()

EVENT_BUS_NAME = os.environ.get("EVENT_BUS_NAME", "ndeya-cape-explore-events-dev")
EVENT_SOURCE = "ndeya.cape-explore"


class EventPublisher:
    def __init__(self, bus_name: str | None = None):
        self.client = boto3.client("events", region_name=os.environ.get("AWS_REGION", "eu-west-1"))
        self.bus_name = bus_name or EVENT_BUS_NAME

    def publish(self, detail_type: str, detail: dict[str, Any]) -> None:
        """Publish an event to EventBridge. Fire-and-forget — logs errors but does not raise."""
        try:
            response = self.client.put_events(
                Entries=[
                    {
                        "Source": EVENT_SOURCE,
                        "DetailType": detail_type,
                        "Detail": json.dumps(detail, default=str),
                        "EventBusName": self.bus_name,
                    }
                ]
            )
            failed = response.get("FailedEntryCount", 0)
            if failed > 0:
                logger.error("EventBridge publish failed", extra={"detail_type": detail_type, "response": response})
            else:
                logger.info("Event published", extra={"detail_type": detail_type})
        except Exception:
            logger.exception("Failed to publish event", extra={"detail_type": detail_type})
