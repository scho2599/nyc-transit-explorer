""" Command-line entry point for the NYC Transit Explorer """

import argparse
from errors import (StationNotFoundError, LandmarkNotFoundError, InvalidLineError, FavoritesError)
from favorites import Favorites
from logging_database import LoggingStationDatabase
from station_database import StationDatabase

STATIONS_FILE = "data/stations.csv"
LANDMARKS_FILE = "data/landmarks.csv"
FAVORITES_FILE = "data/favorites.txt"


def parse_args(argv=None):
    """ Reads the command line arguments """
    parser = argparse.ArgumentParser(description="Explore the NYC train system.")
    subparsers = parser.add_subparsers(dest="command", required=True)

    nearest = subparsers.add_parser("nearest", help="find stations near a landmark")
    nearest.add_argument("--landmark", required=True, help="landmark name")
    nearest.add_argument("--count", type=int, default=1,
                         help="how many stations to show (default 1)")

    search = subparsers.add_parser("search", help="find stations by name or line")
    group = search.add_mutually_exclusive_group(required=True)
    group.add_argument("--name", help="part of a station name")
    group.add_argument("--line", help="a subway line, like A or 7")

    favorites = subparsers.add_parser("favorites", help="manage favorite stations")
    group = favorites.add_mutually_exclusive_group(required=True)
    group.add_argument("--add", help="add a station to your favorites")
    group.add_argument("--remove", help="remove a station from your favorites")
    group.add_argument("--list", action="store_true", dest="show_list",
                       help="show your favorite stations")

    subparsers.add_parser("landmarks", help="show the available landmarks")

    return parser.parse_args(argv)


def format_stations(stations):
    """ Turns a list of stations into text, one station per line """
    lines = []
    for station in stations:
        lines.append(str(station))
    return "\n".join(lines)


def nearest_command(db, landmark_name, count):
    """ Returns text showing the closest stations to a landmark """
    results = db.nearest_stations(landmark_name, count)
    landmark = db.find_landmark(landmark_name)

    lines = [f"Closest stations to {landmark.name}:"]
    for station, distance in results:
        lines.append(f"{distance:.2f} mi - {station}")
    return "\n".join(lines)


def search_command(db, name, line):
    """ Returns text showing the stations found by name or by lin """
    if name is not None:
        stations = db.search_by_name(name)
    else:
        stations = db.search_by_line(line)

    return f"{len(stations)} station(s) found:\n" + format_stations(stations)


def favorites_command(favorites, add, remove, show_list):
    """ Add, remove, or list favorites and return text about what happened """
    if add is not None:
        station = favorites.add(add)
        return f"Added {station.name} to your favorites."
    if remove is not None:
        station = favorites.remove(remove)
        return f"Removed {station.name} from your favorites."

    stations = favorites.get_stations()
    if len(stations) == 0:
        return "You have no favorites just yet."
    return "Your favorites:\n" + format_stations(stations)


def landmarks_command(db):
    """ Returns text listing every landmark name """
    names = []
    for landmark in db.landmarks.values():
        names.append(landmark.name)
    return "Available landmarks:\n" + "\n".join(sorted(names))


def main(argv=None):
    """ Run the program """
    args = parse_args(argv)

    try:
        db = LoggingStationDatabase(STATIONS_FILE, LANDMARKS_FILE)
        plain_db = StationDatabase(STATIONS_FILE, LANDMARKS_FILE)
        favorites = Favorites(plain_db, FAVORITES_FILE)

        if args.command == "nearest":
            print(nearest_command(db, args.landmark, args.count))
        elif args.command == "search":
            print(search_command(db, args.name, args.line))
        elif args.command == "favorites":
            print(favorites_command(favorites, args.add, args.remove,
                                    args.show_list))
        elif args.command == "landmarks":
            print(landmarks_command(db))

    except (StationNotFoundError, LandmarkNotFoundError,
            InvalidLineError, FavoritesError, ValueError) as error:
        print(f"Error: {error}")
    except FileNotFoundError as error:
        print(f"Could not find a data file: {error.filename}")


if __name__ == "__main__": 
    main()