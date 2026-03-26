"""Tests for Haversine distance calculation."""

import pytest

from utils.haversine import haversine_km, route_distance_km


class TestHaversine:
    def test_same_point_returns_zero(self):
        assert haversine_km(-33.9249, 18.4241, -33.9249, 18.4241) == 0.0

    def test_cape_town_cbd_to_table_mountain(self):
        # CBD (~-33.9249, 18.4241) to Table Mountain cableway (~-33.9575, 18.4034)
        dist = haversine_km(-33.9249, 18.4241, -33.9575, 18.4034)
        assert 3.0 < dist < 5.0  # ~4 km

    def test_cape_town_to_stellenbosch(self):
        # CBD to Stellenbosch (~-33.9321, 18.8602) — ~50 km
        dist = haversine_km(-33.9249, 18.4241, -33.9321, 18.8602)
        assert 35.0 < dist < 50.0

    def test_cape_town_to_cape_point(self):
        # CBD to Cape Point (~-34.3568, 18.4970) — ~55 km
        dist = haversine_km(-33.9249, 18.4241, -34.3568, 18.4970)
        assert 45.0 < dist < 60.0


class TestRouteDistance:
    def test_empty_returns_zero(self):
        assert route_distance_km([]) == 0.0

    def test_single_point_returns_zero(self):
        assert route_distance_km([(-33.9249, 18.4241)]) == 0.0

    def test_round_trip_is_roughly_double(self):
        start = (-33.9249, 18.4241)
        end = (-33.9575, 18.4034)
        one_way = route_distance_km([start, end])
        round_trip = route_distance_km([start, end, start])
        assert abs(round_trip - 2 * one_way) < 0.1

    def test_multi_stop_route(self):
        coords = [
            (-33.9249, 18.4241),  # CBD
            (-33.9575, 18.4034),  # Table Mountain
            (-33.9879, 18.3769),  # Hout Bay
        ]
        dist = route_distance_km(coords)
        assert dist > 0
