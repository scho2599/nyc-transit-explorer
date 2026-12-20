""" pytest tests for NYC Transit Explorer """

import pytest

from locations import Location, haversine_miles
from station import Station, Landmark


# Location and distance tests 

def test_location_stores_values():
    place = Location("Test Place", "40.5", "-73.5")
    assert place.name == "Test Place"
    assert place.latitude == 40.5
    assert place.longitude == -73.5


def test_distance_to_self_is_zero():
    place = Location("Test Place", 40.7, -73.9)
    assert place.distance_to(place) == 0


def test_distance_is_symmetric():
    a = Location("A", 40.7484, -73.9857)
    b = Location("B", 40.7580, -73.9855)
    assert a.distance_to(b) == pytest.approx(b.distance_to(a))


def test_known_distance():
    empire_state = Location("Empire State Building", 40.7484, -73.9857)
    times_square = Location("Times Square", 40.7580, -73.9855)
    assert empire_state.distance_to(times_square) == pytest.approx(0.66, abs=0.05)


def test_haversine_function_directly():
    assert haversine_miles(40.0, -73.0, 40.0, -73.0) == 0


# Station tests

def test_station_is_a_location():
    station = Station("Times Sq-42 St", "Manhattan", ["N", "1"],
                      40.7553, -73.9872, True)
    assert isinstance(station, Location)


def test_station_lines_are_a_set_without_duplicates():
    station = Station("Test", "Manhattan", ["A", "C", "A"], 40.7, -73.9, True)
    assert station.lines == {"A", "C"}


def test_station_serves_line():
    station = Station("Test", "Manhattan", ["A", "C", "E"], 40.7, -73.9, True)
    assert station.serves_line("A")
    assert station.serves_line("c")
    assert not station.serves_line("Q")


def test_station_str_shows_details():
    accessible = Station("Test Station", "Queens", ["7"], 40.7, -73.9, True)
    not_accessible = Station("Other Station", "Queens", ["7"], 40.7, -73.9, False)
    assert "Test Station" in str(accessible)
    assert "Queens" in str(accessible)
    assert "not accessible" not in str(accessible)
    assert "not accessible" in str(not_accessible)


# Landmark tests

def test_landmark_is_a_location():
    landmark = Landmark("Bryant Park", "Manhattan", 40.7536, -73.9832)
    assert isinstance(landmark, Location)
    assert landmark.borough == "Manhattan"


def test_station_distance_to_landmark():
    station = Station("Grand Central-42 St", "Manhattan", ["4", "5", "6"],
                      40.7527, -73.9772, True)
    landmark = Landmark("Bryant Park", "Manhattan", 40.7536, -73.9832)
    assert station.distance_to(landmark) < 0.5