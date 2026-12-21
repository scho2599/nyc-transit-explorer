""" pytest tests for NYC Transit Explorer """

import pytest

from locations import Location, haversine_miles
from station import Station, Landmark
from station_database import StationDatabase, clean_line, clean_text
from favorites import Favorites
from logging_database import LoggingStationDatabase
from transit import (parse_args, nearest_command, search_command, favorites_command, landmarks_command, main, interactive_mode)
from errors import (StationNotFoundError, LandmarkNotFoundError, InvalidLineError, FavoritesError)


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
    

# StationDatabase test

def make_database(): 
    return StationDatabase("data/stations.csv", "data/landmarks.csv")


def test_database_load_stations_and_landmarks():
    db = make_database()
    assert len(db.stations) > 0
    assert len(db.landmarks) > 0
    
    
def test_loaded_station_has_correct_type_and_lines():
    db = make_database()
    station = db.search_by_name("Times Sq")[0]
    assert isinstance(station, Station)
    assert station.serves_line("N")
    

def test_search_by_name_ignores_capitals():
    db = make_database()
    results = db.search_by_name("TIMES SQ")
    assert len(results) == 1
    assert results[0].name == "Times Sq-42 St"


def test_search_by_line():
    db = make_database()
    results = db.search_by_line("L")
    assert len(results) > 0
    for station in results:
        assert station.serves_line("L")


def test_find_landmark_ignores_capitals():
    db = make_database()
    landmark = db.find_landmark("empire state building")
    assert landmark.name == "Empire State Building"


def test_nearest_station_to_empire_state_building():
    db = make_database()
    results = db.nearest_stations("Empire State Building")
    station, distance = results[0]
    assert station.name == "34 St-Herald Sq"
    assert distance < 0.5


def test_nearest_stations_count_and_order():
    db = make_database()
    results = db.nearest_stations("Times Square", 3)
    assert len(results) == 3
    assert results[0][1] <= results[1][1] <= results[2][1]

# Error tests

def test_search_by_name_with_no_match():
    db = make_database()
    with pytest.raises(StationNotFoundError):
        db.search_by_name("lalala")


def test_search_by_name_cleans_extra_spaces():
    db = make_database()
    results = db.search_by_name("  times    sq  ")
    assert results[0].name == "Times Sq-42 St"


def test_search_by_line_lowercase_works():
    db = make_database()
    results = db.search_by_line("a")
    assert len(results) > 0


def test_search_by_line_invalid_format():
    db = make_database()
    for bad_line in ["AB", "", "!", "12"]:
        with pytest.raises(InvalidLineError):
            db.search_by_line(bad_line)


def test_find_landmark_not_found():
    db = make_database()
    with pytest.raises(LandmarkNotFoundError):
        db.find_landmark("Not A Real Place")


def test_nearest_stations_unknown_landmark():
    db = make_database()
    with pytest.raises(LandmarkNotFoundError):
        db.nearest_stations("Not A Real Place")


def test_nearest_stations_bad_count():
    db = make_database()
    with pytest.raises(ValueError):
        db.nearest_stations("Times Square", 0)


def test_clean_line():
    assert clean_line("  a ") == "A"
    assert clean_line("7") == "7"


def test_clean_text():
    assert clean_text("  a    b  ") == "a b"


def test_missing_file_raises_error():
    with pytest.raises(FileNotFoundError):
        StationDatabase("data/nope.csv", "data/landmarks.csv")
        
        
# Favorites test

def make_favorites(tmp_path):
    db = make_database()
    return Favorites(db, str(tmp_path / "favorites.txt"))


def test_favorites_start_empty_when_no_file(tmp_path):
    favorites = make_favorites(tmp_path)
    assert favorites.names == []


def test_add_favorite_by_partial_name(tmp_path):
    favorites = make_favorites(tmp_path)
    station = favorites.add("times sq")
    assert station.name == "Times Sq-42 St"
    assert favorites.names == ["Times Sq-42 St"]


def test_favorites_are_saved_to_file(tmp_path):
    favorites = make_favorites(tmp_path)
    favorites.add("times sq")
    new_favorites = make_favorites(tmp_path)
    assert new_favorites.names == ["Times Sq-42 St"]


def test_add_duplicate_favorite_raises_error(tmp_path):
    favorites = make_favorites(tmp_path)
    favorites.add("times sq")
    with pytest.raises(FavoritesError):
        favorites.add("Times Sq")


def test_add_unclear_name_raises_error(tmp_path):
    favorites = make_favorites(tmp_path)
    with pytest.raises(FavoritesError):
        favorites.add("42 St")


def test_add_unknown_station_raises_error(tmp_path):
    favorites = make_favorites(tmp_path)
    with pytest.raises(StationNotFoundError):
        favorites.add("zzzz")


def test_exact_name_wins_over_partial_matches(tmp_path):
    favorites = make_favorites(tmp_path)
    favorites.add("14 St")
    assert favorites.names == ["14 St"]


def test_remove_favorite(tmp_path):
    favorites = make_favorites(tmp_path)
    favorites.add("bedford")
    favorites.remove("Bedford")
    assert favorites.names == []
    new_favorites = make_favorites(tmp_path)
    assert new_favorites.names == []


def test_remove_station_that_is_not_a_favorite(tmp_path):
    favorites = make_favorites(tmp_path)
    with pytest.raises(FavoritesError):
        favorites.remove("bedford")


def test_get_stations_is_sorted(tmp_path):
    favorites = make_favorites(tmp_path)
    favorites.add("times sq")
    favorites.add("bedford")
    stations = favorites.get_stations()
    assert stations[0].name == "Bedford Av"
    assert stations[1].name == "Times Sq-42 St"
    
    
# LoggingStationDatabase tests

def make_logging_database():
    return LoggingStationDatabase("data/stations.csv", "data/landmarks.csv")


def test_logging_database_is_a_station_database():
    db = make_logging_database()
    assert isinstance(db, StationDatabase)


def test_log_starts_empty():
    db = make_logging_database()
    assert db.log == []


def test_search_by_name_is_logged_and_still_returns_results():
    db = make_logging_database()
    results = db.search_by_name("times sq")
    assert len(results) == 1
    assert len(db.log) == 1
    assert "times sq" in db.log[0]


def test_search_by_line_is_logged():
    db = make_logging_database()
    db.search_by_line("L")
    assert len(db.log) == 1
    assert "line: L" in db.log[0]


def test_nearest_search_is_logged():
    db = make_logging_database()
    db.nearest_stations("Empire State Building", 2)
    assert len(db.log) == 1
    assert "Empire State Building" in db.log[0]


def test_failed_search_still_raises_and_is_not_logged():
    db = make_logging_database()
    with pytest.raises(StationNotFoundError):
        db.search_by_name("zzzz")
    assert db.log == []


def test_summary_with_no_searches():
    db = make_logging_database()
    assert "No searches" in db.get_summary()


def test_summary_lists_each_search():
    db = make_logging_database()
    db.search_by_name("times sq")
    db.search_by_line("L")
    summary = db.get_summary()
    assert "Searches this session: 2" in summary
    assert "1." in summary
    assert "2." in summary
    
    
# Transit.py tests
 
def test_parse_args_nearest():
    args = parse_args(["nearest", "--landmark", "Times Square", "--count", "3"])
    assert args.command == "nearest"
    assert args.landmark == "Times Square"
    assert args.count == 3


def test_parse_args_default_count_is_one():
    args = parse_args(["nearest", "--landmark", "Times Square"])
    assert args.count == 1


def test_parse_args_bad_count_exits():
    with pytest.raises(SystemExit):
        parse_args(["nearest", "--landmark", "Times Square", "--count", "abc"])


def test_parse_args_search_needs_name_or_line():
    with pytest.raises(SystemExit):
        parse_args(["search"])


def test_parse_args_no_command_exits():
    with pytest.raises(SystemExit):
        parse_args([])


def test_nearest_command_text():
    db = make_database()
    text = nearest_command(db, "Empire State Building", 2)
    assert "Closest stations to Empire State Building" in text
    assert "34 St-Herald Sq" in text
    assert len(text.splitlines()) == 3


def test_search_command_by_name():
    db = make_database()
    text = search_command(db, "times sq", None)
    assert "1 station(s) found" in text
    assert "Times Sq-42 St" in text


def test_search_command_by_line():
    db = make_database()
    text = search_command(db, None, "L")
    assert "Bedford Av" in text


def test_favorites_command_add_list_remove(tmp_path):
    favorites = make_favorites(tmp_path)
    message = favorites_command(favorites, "times sq", None, False)
    assert "Added Times Sq-42 St" in message
    listing = favorites_command(favorites, None, None, True)
    assert "Times Sq-42 St" in listing
    message = favorites_command(favorites, None, "times sq", False)
    assert "Removed Times Sq-42 St" in message


def test_favorites_command_empty_list(tmp_path):
    favorites = make_favorites(tmp_path)
    text = favorites_command(favorites, None, None, True)
    assert "no favorites" in text


def test_landmarks_command():
    db = make_database()
    assert "Empire State Building" in landmarks_command(db)


def test_main_prints_nearest_result(capsys):
    main(["nearest", "--landmark", "Empire State Building"])
    output = capsys.readouterr().out
    assert "34 St-Herald Sq" in output


def test_main_shows_friendly_error_for_unknown_landmark(capsys):
    main(["nearest", "--landmark", "Nowhere"])
    output = capsys.readouterr().out
    assert "Error:" in output
    assert "Traceback" not in output


def test_main_shows_error_for_invalid_line(capsys):
    main(["search", "--line", "AB"])
    output = capsys.readouterr().out
    assert "Error:" in output


def test_main_shows_error_for_bad_count(capsys):
    main(["nearest", "--landmark", "Times Square", "--count", "0"])
    output = capsys.readouterr().out
    assert "Count must be at least 1" in output
    
    
# Interactive mode tests


def run_interactive(monkeypatch, tmp_path, typed):
    """Pretend the user typed the given answers, then run interactive mode."""
    answers = iter(typed)
    monkeypatch.setattr("builtins.input", lambda prompt="": next(answers))
    interactive_mode(make_logging_database(), make_favorites(tmp_path))


def test_parse_args_interactive():
    args = parse_args(["interactive"])
    assert args.command == "interactive"


def test_interactive_quit_with_no_searches(monkeypatch, tmp_path, capsys):
    run_interactive(monkeypatch, tmp_path, ["8"])
    output = capsys.readouterr().out
    assert "No searches were made this session." in output
    assert "Goodbye" in output


def test_interactive_nearest_search(monkeypatch, tmp_path, capsys):
    run_interactive(monkeypatch, tmp_path,
                    ["1", "Empire State Building", "", "8"])
    output = capsys.readouterr().out
    assert "34 St-Herald Sq" in output
    assert "Searches this session: 1" in output


def test_interactive_summary_counts_several_searches(monkeypatch, tmp_path, capsys):
    run_interactive(monkeypatch, tmp_path, ["2", "times sq", "3", "L", "8"])
    output = capsys.readouterr().out
    assert "Searches this session: 2" in output


def test_interactive_error_does_not_end_the_program(monkeypatch, tmp_path, capsys):
    run_interactive(monkeypatch, tmp_path, ["3", "AB", "2", "times sq", "8"])
    output = capsys.readouterr().out
    assert "Error:" in output
    assert "Times Sq-42 St" in output
    assert "Searches this session: 1" in output


def test_interactive_bad_menu_choice(monkeypatch, tmp_path, capsys):
    run_interactive(monkeypatch, tmp_path, ["9", "8"])
    output = capsys.readouterr().out
    assert "Please choose a number from 1 to 8." in output


def test_interactive_bad_count(monkeypatch, tmp_path, capsys):
    run_interactive(monkeypatch, tmp_path, ["1", "Times Square", "abc", "8"])
    output = capsys.readouterr().out
    assert "whole number" in output


def test_interactive_favorites(monkeypatch, tmp_path, capsys):
    run_interactive(monkeypatch, tmp_path,
                    ["4", "times sq", "6", "5", "times sq", "6", "8"])
    output = capsys.readouterr().out
    assert "Added Times Sq-42 St" in output
    assert "Your favorites:" in output
    assert "Removed Times Sq-42 St" in output
    assert "no favorites" in output
    
    
# Extra Tests 

def test_favorites_load_skips_blank_lines(tmp_path):
    file = tmp_path / "favorites.txt"
    file.write_text("Times Sq-42 St\n\nBedford Av\n")
    favorites = Favorites(make_database(), str(file))
    assert favorites.names == ["Times Sq-42 St", "Bedford Av"]
    
    
def test_search_by_name_with_empty_text():
    db = make_database()
    with pytest.raises(StationNotFoundError):
        db.search_by_name(" ")
        

def test_location_str():
    place = Location("Test Place", 50.5, -60.5)
    assert "Test Place" in str(place)
    assert "50.5" in str(place)
    
    
def test_landmark_str():
    landmark = Landmark("Bryant Park", "Manhattan", 40.7536, -73.9832)
    assert "Bryant Park" in str(landmark)
    assert "Manhattan" in str(landmark)
    

def test_main_search_by_name(capsys):
    main(["search", "--name", "times sq"])
    output = capsys.readouterr().out
    assert "Times Sq-42 St" in output
    
def test_search_by_line_with_no_stations():
    db = make_database()
    with pytest.raises(StationNotFoundError):
        db.search_by_line("X")
        
        
