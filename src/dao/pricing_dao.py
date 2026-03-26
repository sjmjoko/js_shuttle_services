"""DynamoDB data access layer for Pricing configuration."""

from __future__ import annotations

import os
from typing import Any

import boto3
from aws_lambda_powertools import Logger

from exceptions.errors import PricingConfigNotFoundError
from models.pricing import PricingConfig

logger = Logger()

TABLE_NAME = os.environ.get("DYNAMODB_TABLE", "ndeya-cape-explore-dev")


class PricingDao:
    def __init__(self, table_name: str | None = None):
        dynamodb = boto3.resource("dynamodb", region_name=os.environ.get("AWS_REGION", "eu-west-1"))
        self.table = dynamodb.Table(table_name or TABLE_NAME)

    def _config_to_item(self, config: PricingConfig) -> dict[str, Any]:
        return {
            "PK": "CONFIG#PRICING",
            "SK": "CURRENT",
            "flagfall": str(config.flagfall),
            "perKmRate": str(config.per_km_rate),
            "dwellPerHourRate": str(config.dwell_per_hour_rate),
            "vehicleMultipliers": {
                "sedan": str(config.vehicle_multipliers.sedan),
                "minivan": str(config.vehicle_multipliers.minivan),
                "minibus": str(config.vehicle_multipliers.minibus),
            },
            "peakSurcharge": str(config.peak_surcharge),
            "afterHoursSurcharge": str(config.after_hours_surcharge),
            "airportFee": str(config.airport_fee),
            "childSeatFee": str(config.child_seat_fee),
            "guideFeePerHour": str(config.guide_fee_per_hour),
            "multiStopDiscount": str(config.multi_stop_discount),
            "roundTripDiscountPct": str(config.round_trip_discount_pct),
            "minimumPrice": str(config.minimum_price),
        }

    def _item_to_config(self, item: dict[str, Any]) -> PricingConfig:
        vm = item.get("vehicleMultipliers", {})
        return PricingConfig(
            flagfall=float(item["flagfall"]),
            perKmRate=float(item["perKmRate"]),
            dwellPerHourRate=float(item["dwellPerHourRate"]),
            vehicleMultipliers={
                "sedan": float(vm.get("sedan", 1.0)),
                "minivan": float(vm.get("minivan", 1.2)),
                "minibus": float(vm.get("minibus", 1.5)),
            },
            peakSurcharge=float(item["peakSurcharge"]),
            afterHoursSurcharge=float(item["afterHoursSurcharge"]),
            airportFee=float(item["airportFee"]),
            childSeatFee=float(item["childSeatFee"]),
            guideFeePerHour=float(item["guideFeePerHour"]),
            multiStopDiscount=float(item["multiStopDiscount"]),
            roundTripDiscountPct=float(item["roundTripDiscountPct"]),
            minimumPrice=float(item["minimumPrice"]),
        )

    def get_config(self) -> PricingConfig:
        response = self.table.get_item(Key={"PK": "CONFIG#PRICING", "SK": "CURRENT"})
        item = response.get("Item")
        if not item:
            raise PricingConfigNotFoundError()
        return self._item_to_config(item)

    def put_config(self, config: PricingConfig) -> PricingConfig:
        item = self._config_to_item(config)
        self.table.put_item(Item=item)
        logger.info("Saved pricing config")
        return config
