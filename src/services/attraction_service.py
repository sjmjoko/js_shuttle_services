"""Business logic for Attraction catalog."""

from __future__ import annotations

from typing import Optional

from dao.attraction_dao import AttractionDao
from models.attraction import Attraction


class AttractionService:
    def __init__(self, dao: AttractionDao | None = None):
        self.dao = dao or AttractionDao()

    def get_attraction(self, attraction_id: str) -> Attraction:
        return self.dao.get_by_id(attraction_id)

    def list_attractions(
        self,
        region: str | None = None,
        category: str | None = None,
        limit: int = 100,
        next_token: Optional[dict] = None,
    ) -> tuple[list[Attraction], Optional[dict]]:
        if region:
            return self.dao.list_by_region(region, limit, next_token)
        if category:
            return self.dao.list_by_category(category, limit, next_token)
        return self.dao.list_all(limit, next_token)
