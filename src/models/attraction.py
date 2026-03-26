"""Pydantic models for Attraction entity."""

from __future__ import annotations

from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field


class Region(str, Enum):
    CITY_BOWL = "CITY_BOWL"
    ATLANTIC_SEABOARD = "ATLANTIC_SEABOARD"
    SOUTHERN_SUBURBS = "SOUTHERN_SUBURBS"
    CAPE_PENINSULA = "CAPE_PENINSULA"
    WINELANDS = "WINELANDS"
    WEST_COAST = "WEST_COAST"
    FALSE_BAY = "FALSE_BAY"
    CAPE_FLATS = "CAPE_FLATS"
    HELDERBERG = "HELDERBERG"
    NORTHERN_SUBURBS = "NORTHERN_SUBURBS"


class AttractionCategory(str, Enum):
    NATURE = "NATURE"
    BEACH = "BEACH"
    WINE = "WINE"
    CULTURE = "CULTURE"
    ADVENTURE = "ADVENTURE"
    HISTORY = "HISTORY"
    FOOD = "FOOD"
    WILDLIFE = "WILDLIFE"
    SHOPPING = "SHOPPING"
    LANDMARK = "LANDMARK"


class Attraction(BaseModel):
    attraction_id: str = Field(..., alias="attractionId")
    name: str
    description: str
    region: Region
    category: AttractionCategory
    latitude: float
    longitude: float
    address: str
    image_url: Optional[str] = Field(None, alias="imageUrl")
    recommended_dwell_minutes: int = Field(60, alias="recommendedDwellMinutes")
    is_airport: bool = Field(False, alias="isAirport")
    opening_hours: Optional[str] = Field(None, alias="openingHours")
    rating: Optional[float] = Field(None, ge=0, le=5)
    tags: list[str] = Field(default_factory=list)

    model_config = {"populate_by_name": True}
