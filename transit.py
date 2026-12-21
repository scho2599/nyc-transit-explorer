""" Command-line entry point for the NYC Transit Explorer """

import argparse
from errors import (StationNotFoundError, LandmarkNotFoundError, InvalidLineError, FavoritesError)
from favorites import Favorites
from logging_database import LoggingStationDatabase
from station_database import StationDatabase

STATIONS_FILE = "data/stations.csv"
LANDMARKS_FILE = "data/landmarks.csv"
FAVORITES_FILE = "data/favorites.txt"

HANDLED_ERRORS = (StationNotFoundError, LandmarkNotFoundError, InvalidLineError,
                  FavoritesError, ValueError)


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
    subparsers.add_parser("interactive", help="run several searches, then see a session summary")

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


MENU = """
NYC Transit Explorer
1. Find the nearest stations to a landmark
2. Search stations by name
3. Search stations by line
4. Add a favorite station
5. Remove a favorite station
6. Show my favorites
7. Show available landmarks
8. Quit
"""


def ask_count():
    """ Ask how many stations to show. Pressing Enter means default to 1"""
    text = input("How many stations? (press Enter for 1): ").strip()
    if text == "":
        return 1
    try:
        return int(text)
    except ValueError:
        raise ValueError("Please type a whole number, like 3.")


def interactive_mode(db, favorites):
    """ Lets the user run many searches, then print the session summary """
    print(MENU)
    while True:
        choice = input("Choose an option (1-8): ").strip()
        if choice == "8":
            break

        try:
            if choice == "1":
                landmark = input("Landmark name: ")
                count = ask_count()
                print(nearest_command(db, landmark, count))
            elif choice == "2":
                text = input("Part of a station name: ")
                print(search_command(db, text, None))
            elif choice == "3":
                line = input("Subway line (like A or 7): ")
                print(search_command(db, None, line))
            elif choice == "4":
                text = input("Station to add: ")
                print(favorites_command(favorites, text, None, False))
            elif choice == "5":
                text = input("Station to remove: ")
                print(favorites_command(favorites, None, text, False))
            elif choice == "6":
                print(favorites_command(favorites, None, None, True))
            elif choice == "7":
                print(landmarks_command(db))
            else:
                print("Please choose a number from 1 to 8.")
        except HANDLED_ERRORS as error:
            print(f"Error: {error}")

    print()
    print(db.get_summary())
    print("Goodbye User!")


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
        elif args.command == "interactive":
            interactive_mode(db, favorites)

    except HANDLED_ERRORS as error:
        print(f"Error: {error}")
    except FileNotFoundError as error:
        print(f"Could not find a data file: {error.filename}")


if __name__ == "__main__": 
    main()