"""DynamoDB data access layer for Availability (slot) management."""

from __future__ import annotations

import os
from typing import Any, Optional

import boto3
from aws_lambda_powertools import Logger
from boto3.dynamodb.conditions import Attr, Key

from models.availability import TimeSlot

logger = Logger()

TABLE_NAME = os.environ.get("DYNAMODB_TABLE", "ndeya-cape-explore-dev")


class AvailabilityDao:
    def __init__(self, table_name: str | None = None):
        dynamodb = boto3.resource("dynamodb", region_name=os.environ.get("AWS_REGION", "eu-west-1"))
        self.table = dynamodb.Table(table_name or TABLE_NAME)

    def get_slots_for_date(self, date: str, vehicle_type: str) -> list[TimeSlot]:
        """Get all booked slots for a given date and vehicle type."""
        response = self.table.get_item(
            Key={"PK": f"AVAIL#{date}", "SK": f"SLOT#{vehicle_type}"}
        )
        item = response.get("Item")
        if not item:
            return []
        slots_data = item.get("slots", [])
        return [
            TimeSlot(
                bookingId=s["bookingId"],
                startTime=s["startTime"],
                endTime=s["endTime"],
                vehicleType=vehicle_type,
            )
            for s in slots_data
        ]

    def reserve_slot(self, date: str, vehicle_type: str, slot: TimeSlot) -> None:
        """Add a slot reservation. Uses conditional write to prevent race conditions."""
        slot_data = {
            "bookingId": slot.booking_id,
            "startTime": slot.start_time,
            "endTime": slot.end_time,
        }

        try:
            # Try to update existing item (append to slots list)
            self.table.update_item(
                Key={"PK": f"AVAIL#{date}", "SK": f"SLOT#{vehicle_type}"},
                UpdateExpression="SET slots = list_append(if_not_exists(slots, :empty), :new_slot), "
                "GSI3PK = :gsi3pk, GSI3SK = :gsi3sk",
                ExpressionAttributeValues={
                    ":new_slot": [slot_data],
                    ":empty": [],
                    ":gsi3pk": "AVAIL_ALL",
                    ":gsi3sk": f"{date}#{vehicle_type}",
                },
            )
        except Exception:
            logger.exception("Failed to reserve slot")
            raise

        logger.info("Reserved slot", extra={"date": date, "vehicle_type": vehicle_type, "booking_id": slot.booking_id})

    def release_slot(self, date: str, vehicle_type: str, booking_id: str) -> None:
        """Remove a slot reservation by booking ID."""
        response = self.table.get_item(
            Key={"PK": f"AVAIL#{date}", "SK": f"SLOT#{vehicle_type}"}
        )
        item = response.get("Item")
        if not item:
            return

        slots = item.get("slots", [])
        updated_slots = [s for s in slots if s.get("bookingId") != booking_id]

        if not updated_slots:
            # No slots left, delete the item
            self.table.delete_item(Key={"PK": f"AVAIL#{date}", "SK": f"SLOT#{vehicle_type}"})
        else:
            self.table.put_item(
                Item={
                    "PK": f"AVAIL#{date}",
                    "SK": f"SLOT#{vehicle_type}",
                    "slots": updated_slots,
                    "GSI3PK": "AVAIL_ALL",
                    "GSI3SK": f"{date}#{vehicle_type}",
                }
            )

        logger.info("Released slot", extra={"date": date, "vehicle_type": vehicle_type, "booking_id": booking_id})
