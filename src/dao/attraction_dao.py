"""DynamoDB data access layer for Attraction entities."""

from __future__ import annotations

import os
from typing import Any, Optional

import boto3
from aws_lambda_powertools import Logger
from boto3.dynamodb.conditions import Key

from exceptions.errors import AttractionNotFoundError
from models.attraction import Attraction

logger = Logger()

TABLE_NAME = os.environ.get("DYNAMODB_TABLE", "ndeya-cape-explore-dev")


class AttractionDao:
    def __init__(self, table_name: str | None = None):
        dynamodb = boto3.resource("dynamodb", region_name=os.environ.get("AWS_REGION", "eu-west-1"))
        self.table = dynamodb.Table(table_name or TABLE_NAME)

    def _attraction_to_item(self, attraction: Attraction) -> dict[str, Any]:
        item: dict[str, Any] = {
            "PK": f"ATTRACTION#{attraction.attraction_id}",
            "SK": "METADATA",
            "attractionId": attraction.attraction_id,
            "name": attraction.name,
            "description": attraction.description,
            "region": attraction.region.value if hasattr(attraction.region, "value") else attraction.region,
            "category": attraction.category.value if hasattr(attraction.category, "value") else attraction.category,
            "latitude": str(attraction.latitude),
            "longitude": str(attraction.longitude),
            "address": attraction.address,
            "recommendedDwellMinutes": attraction.recommended_dwell_minutes,
            "isAirport": attraction.is_airport,
            "tags": attraction.tags,
            # GSI keys
            "GSI1PK": f"REGION#{attraction.region.value if hasattr(attraction.region, 'value') else attraction.region}",
            "GSI1SK": attraction.name,
            "GSI2PK": f"CATEGORY#{attraction.category.value if hasattr(attraction.category, 'value') else attraction.category}",
            "GSI2SK": attraction.name,
            "GSI3PK": "ATTRACTION_ALL",
            "GSI3SK": f"{attraction.region.value if hasattr(attraction.region, 'value') else attraction.region}#{attraction.name}",
        }
        if attraction.image_url:
            item["imageUrl"] = attraction.image_url
        if attraction.opening_hours:
            item["openingHours"] = attraction.opening_hours
        if attraction.rating is not None:
            item["rating"] = str(attraction.rating)
        return item

    def _item_to_attraction(self, item: dict[str, Any]) -> Attraction:
        return Attraction(
            attractionId=item["attractionId"],
            name=item["name"],
            description=item["description"],
            region=item["region"],
            category=item["category"],
            latitude=float(item["latitude"]),
            longitude=float(item["longitude"]),
            address=item["address"],
            imageUrl=item.get("imageUrl"),
            recommendedDwellMinutes=item.get("recommendedDwellMinutes", 60),
            isAirport=item.get("isAirport", False),
            openingHours=item.get("openingHours"),
            rating=float(item["rating"]) if item.get("rating") is not None else None,
            tags=item.get("tags", []),
        )

    def put(self, attraction: Attraction) -> Attraction:
        item = self._attraction_to_item(attraction)
        self.table.put_item(Item=item)
        logger.info("Saved attraction", extra={"attraction_id": attraction.attraction_id})
        return attraction

    def get_by_id(self, attraction_id: str) -> Attraction:
        response = self.table.get_item(Key={"PK": f"ATTRACTION#{attraction_id}", "SK": "METADATA"})
        item = response.get("Item")
        if not item:
            raise AttractionNotFoundError(attraction_id)
        return self._item_to_attraction(item)

    def list_all(self, limit: int = 100, next_token: Optional[dict] = None) -> tuple[list[Attraction], Optional[dict]]:
        kwargs: dict[str, Any] = {
            "IndexName": "GSI3",
            "KeyConditionExpression": Key("GSI3PK").eq("ATTRACTION_ALL"),
            "Limit": limit,
        }
        if next_token:
            kwargs["ExclusiveStartKey"] = next_token
        response = self.table.query(**kwargs)
        attractions = [self._item_to_attraction(item) for item in response.get("Items", [])]
        last_key = response.get("LastEvaluatedKey")
        return attractions, last_key

    def list_by_region(self, region: str, limit: int = 50, next_token: Optional[dict] = None) -> tuple[list[Attraction], Optional[dict]]:
        kwargs: dict[str, Any] = {
            "IndexName": "GSI1",
            "KeyConditionExpression": Key("GSI1PK").eq(f"REGION#{region}"),
            "Limit": limit,
        }
        if next_token:
            kwargs["ExclusiveStartKey"] = next_token
        response = self.table.query(**kwargs)
        attractions = [self._item_to_attraction(item) for item in response.get("Items", [])]
        last_key = response.get("LastEvaluatedKey")
        return attractions, last_key

    def list_by_category(self, category: str, limit: int = 50, next_token: Optional[dict] = None) -> tuple[list[Attraction], Optional[dict]]:
        kwargs: dict[str, Any] = {
            "IndexName": "GSI2",
            "KeyConditionExpression": Key("GSI2PK").eq(f"CATEGORY#{category}"),
            "Limit": limit,
        }
        if next_token:
            kwargs["ExclusiveStartKey"] = next_token
        response = self.table.query(**kwargs)
        attractions = [self._item_to_attraction(item) for item in response.get("Items", [])]
        last_key = response.get("LastEvaluatedKey")
        return attractions, last_key
