"""Tests for AttractionDao."""

import pytest
from moto import mock_aws

from dao.attraction_dao import AttractionDao
from exceptions.errors import AttractionNotFoundError
from models.attraction import Attraction


@pytest.fixture
def attraction_dao(dynamodb_table):
    dao = AttractionDao(table_name="ndeya-cape-explore-test")
    dao.table = dynamodb_table
    return dao


@pytest.fixture
def sample_attraction():
    return Attraction(
        attractionId="table-mountain",
        name="Table Mountain",
        description="Iconic flat-topped mountain",
        region="CITY_BOWL",
        category="NATURE",
        latitude=-33.9575,
        longitude=18.4034,
        address="Tafelberg Rd, Cape Town",
        recommendedDwellMinutes=120,
        isAirport=False,
        rating=4.8,
        tags=["hiking", "views", "nature"],
    )


class TestAttractionDao:
    @mock_aws
    def test_put_and_get(self, attraction_dao, sample_attraction):
        attraction_dao.put(sample_attraction)
        result = attraction_dao.get_by_id("table-mountain")
        assert result.name == "Table Mountain"
        assert result.region == "CITY_BOWL" or result.region.value == "CITY_BOWL"
        assert result.latitude == pytest.approx(-33.9575)

    @mock_aws
    def test_get_not_found(self, attraction_dao):
        with pytest.raises(AttractionNotFoundError):
            attraction_dao.get_by_id("nonexistent")

    @mock_aws
    def test_list_all(self, attraction_dao, sample_attraction):
        attraction_dao.put(sample_attraction)
        attractions, next_token = attraction_dao.list_all()
        assert len(attractions) == 1
        assert attractions[0].attraction_id == "table-mountain"

    @mock_aws
    def test_list_by_region(self, attraction_dao, sample_attraction):
        attraction_dao.put(sample_attraction)
        attractions, _ = attraction_dao.list_by_region("CITY_BOWL")
        assert len(attractions) == 1

        attractions, _ = attraction_dao.list_by_region("WINELANDS")
        assert len(attractions) == 0

    @mock_aws
    def test_list_by_category(self, attraction_dao, sample_attraction):
        attraction_dao.put(sample_attraction)
        attractions, _ = attraction_dao.list_by_category("NATURE")
        assert len(attractions) == 1

        attractions, _ = attraction_dao.list_by_category("BEACH")
        assert len(attractions) == 0
