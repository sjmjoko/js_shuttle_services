"""DynamoDB data access layer for Booking entities."""

from __future__ import annotations

import json
import os
from datetime import datetime, timezone
from decimal import Decimal
from typing import Any, Optional

import boto3
from aws_lambda_powertools import Logger
from boto3.dynamodb.conditions import Attr, Key

from exceptions.errors import BookingNotFoundError, ConflictError
from models.booking import Booking, BookingStatus

logger = Logger()


def _sanitize_for_dynamo(obj: Any) -> Any:
    """Recursively convert floats to Decimal for DynamoDB compatibility."""
    if isinstance(obj, float):
        return Decimal(str(obj))
    if isinstance(obj, dict):
        return {k: _sanitize_for_dynamo(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [_sanitize_for_dynamo(v) for v in obj]
    return obj

TABLE_NAME = os.environ.get("DYNAMODB_TABLE", "ndeya-cape-explore-dev")


class BookingDao:
    def __init__(self, table_name: str | None = None):
        dynamodb = boto3.resource("dynamodb", region_name=os.environ.get("AWS_REGION", "eu-west-1"))
        self.table = dynamodb.Table(table_name or TABLE_NAME)

    def _booking_to_item(self, booking: Booking) -> dict[str, Any]:
        now = datetime.now(timezone.utc).isoformat()
        created_at = booking.created_at.isoformat() if booking.created_at else now
        status_val = booking.status.value if hasattr(booking.status, "value") else booking.status

        item: dict[str, Any] = {
            "PK": f"BOOKING#{booking.booking_id}",
            "SK": "METADATA",
            "bookingId": booking.booking_id,
            "customerName": booking.customer_name,
            "customerEmail": booking.customer_email,
            "customerPhone": booking.customer_phone,
            "pickupAddress": booking.pickup_address,
            "pickupLatitude": str(booking.pickup_latitude) if booking.pickup_latitude is not None else "None",
            "pickupLongitude": str(booking.pickup_longitude) if booking.pickup_longitude is not None else "None",
            "destinations": [
                {
                    "attractionId": d.attraction_id,
                    "name": d.name,
                    "latitude": str(d.latitude),
                    "longitude": str(d.longitude),
                    "dwellMinutes": d.dwell_minutes,
                }
                for d in booking.destinations
            ],
            "vehicleType": booking.vehicle_type,
            "passengerCount": booking.passenger_count,
            "childCount": booking.child_count,
            "tourDate": booking.tour_date,
            "pickupTime": booking.pickup_time,
            "roundTrip": booking.round_trip,
            "guideRequired": booking.guide_required,
            "status": status_val,
            "totalPrice": Decimal(str(booking.total_price)),
            "distanceKm": str(booking.distance_km),
            "estimatedHours": str(booking.estimated_hours),
            "priceBreakdown": _sanitize_for_dynamo(booking.price_breakdown),
            "createdAt": created_at,
            # GSI keys
            "GSI1PK": f"BKSTATUS#{status_val}",
            "GSI1SK": f"{created_at}#{booking.booking_id}",
            "GSI2PK": f"BKDATE#{booking.tour_date}",
            "GSI2SK": f"{booking.pickup_time}#{booking.booking_id}",
            "GSI3PK": f"CUSTOMER#{booking.customer_email}",
            "GSI3SK": f"{created_at}#{booking.booking_id}",
        }

        if booking.special_requests:
            item["specialRequests"] = booking.special_requests
        if booking.updated_at:
            item["updatedAt"] = booking.updated_at.isoformat()
        if booking.cancelled_at:
            item["cancelledAt"] = booking.cancelled_at.isoformat()
        if booking.cancellation_reason:
            item["cancellationReason"] = booking.cancellation_reason

        return item

    @staticmethod
    def _safe_float(value: Any, default: float | None = None) -> float | None:
        if value is None or str(value) == "None":
            return default
        return float(value)

    @staticmethod
    def _safe_int(value: Any, default: int = 0) -> int:
        if value is None or str(value) == "None":
            return default
        return int(value)

    def _item_to_booking(self, item: dict[str, Any]) -> Booking:
        destinations = []
        for d in item.get("destinations", []):
            destinations.append({
                "attractionId": d["attractionId"],
                "name": d["name"],
                "latitude": float(d["latitude"]),
                "longitude": float(d["longitude"]),
                "dwellMinutes": d["dwellMinutes"],
            })

        return Booking(
            bookingId=item["bookingId"],
            customerName=item["customerName"],
            customerEmail=item["customerEmail"],
            customerPhone=item["customerPhone"],
            pickupAddress=item["pickupAddress"],
            pickupLatitude=self._safe_float(item.get("pickupLatitude")),
            pickupLongitude=self._safe_float(item.get("pickupLongitude")),
            destinations=destinations,
            vehicleType=item.get("vehicleType"),
            passengerCount=self._safe_int(item.get("passengerCount")),
            childCount=self._safe_int(item.get("childCount"), 0),
            tourDate=item["tourDate"],
            pickupTime=item["pickupTime"],
            roundTrip=item.get("roundTrip", False),
            guideRequired=item.get("guideRequired", False),
            specialRequests=item.get("specialRequests"),
            status=item["status"],
            totalPrice=self._safe_int(item.get("totalPrice"), 0),
            distanceKm=self._safe_float(item.get("distanceKm"), 0) or 0,
            estimatedHours=self._safe_float(item.get("estimatedHours"), 0) or 0,
            priceBreakdown=item.get("priceBreakdown", {}),
            createdAt=item.get("createdAt"),
            updatedAt=item.get("updatedAt"),
            cancelledAt=item.get("cancelledAt"),
            cancellationReason=item.get("cancellationReason"),
        )

    def create(self, booking: Booking) -> Booking:
        item = self._booking_to_item(booking)
        try:
            self.table.put_item(Item=item, ConditionExpression=Attr("PK").not_exists())
        except self.table.meta.client.exceptions.ConditionalCheckFailedException:
            raise ConflictError(f"Booking '{booking.booking_id}' already exists")
        logger.info("Created booking", extra={"booking_id": booking.booking_id})
        return booking

    def get_by_id(self, booking_id: str) -> Booking:
        response = self.table.get_item(Key={"PK": f"BOOKING#{booking_id}", "SK": "METADATA"})
        item = response.get("Item")
        if not item:
            raise BookingNotFoundError(booking_id)
        return self._item_to_booking(item)

    def update_status(self, booking_id: str, new_status: str, extra_attrs: dict[str, Any] | None = None) -> None:
        now = datetime.now(timezone.utc).isoformat()
        update_expr = (
            "SET #status = :status, updatedAt = :now, "
            "GSI1PK = :gsi1pk, GSI1SK = :gsi1sk"
        )
        attr_names: dict[str, str] = {"#status": "status"}
        attr_values: dict[str, Any] = {
            ":status": new_status,
            ":now": now,
            ":gsi1pk": f"BKSTATUS#{new_status}",
            ":gsi1sk": f"{now}#{booking_id}",
        }

        if extra_attrs:
            for i, (key, value) in enumerate(extra_attrs.items()):
                placeholder = f":extra{i}"
                update_expr += f", {key} = {placeholder}"
                attr_values[placeholder] = value

        try:
            self.table.update_item(
                Key={"PK": f"BOOKING#{booking_id}", "SK": "METADATA"},
                UpdateExpression=update_expr,
                ExpressionAttributeNames=attr_names,
                ExpressionAttributeValues=attr_values,
                ConditionExpression=Attr("PK").exists(),
            )
        except self.table.meta.client.exceptions.ConditionalCheckFailedException:
            raise BookingNotFoundError(booking_id)
        logger.info("Updated booking status", extra={"booking_id": booking_id, "new_status": new_status})

    def query_by_status(self, status: str, limit: int = 20, next_token: Optional[dict] = None) -> tuple[list[Booking], Optional[dict]]:
        kwargs: dict[str, Any] = {
            "IndexName": "GSI1",
            "KeyConditionExpression": Key("GSI1PK").eq(f"BKSTATUS#{status}"),
            "Limit": limit,
            "ScanIndexForward": False,
        }
        if next_token:
            kwargs["ExclusiveStartKey"] = next_token
        response = self.table.query(**kwargs)
        bookings = [self._item_to_booking(item) for item in response.get("Items", [])]
        last_key = response.get("LastEvaluatedKey")
        return bookings, last_key

    def query_by_customer(self, email: str, limit: int = 20, next_token: Optional[dict] = None) -> tuple[list[Booking], Optional[dict]]:
        kwargs: dict[str, Any] = {
            "IndexName": "GSI3",
            "KeyConditionExpression": Key("GSI3PK").eq(f"CUSTOMER#{email}"),
            "Limit": limit,
            "ScanIndexForward": False,
        }
        if next_token:
            kwargs["ExclusiveStartKey"] = next_token
        response = self.table.query(**kwargs)
        bookings = [self._item_to_booking(item) for item in response.get("Items", [])]
        last_key = response.get("LastEvaluatedKey")
        return bookings, last_key

    def query_by_date(self, date: str, limit: int = 50, next_token: Optional[dict] = None) -> tuple[list[Booking], Optional[dict]]:
        kwargs: dict[str, Any] = {
            "IndexName": "GSI2",
            "KeyConditionExpression": Key("GSI2PK").eq(f"BKDATE#{date}"),
            "Limit": limit,
        }
        if next_token:
            kwargs["ExclusiveStartKey"] = next_token
        response = self.table.query(**kwargs)
        bookings = [self._item_to_booking(item) for item in response.get("Items", [])]
        last_key = response.get("LastEvaluatedKey")
        return bookings, last_key
