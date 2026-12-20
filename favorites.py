""" Favorites class: keeps a list of favorite stations and saves it to a file """

from errors import FavoritesError
from station_database import clean_text


class Favorites:
    """ Keeps track of the users favorited stations """

    def __init__(self, database, filename):
        """Load any saved favorites from the file."""
        self.database = database
        self.filename = filename
        self.names = []
        self.load()

    def load(self):
        """ Reads the favorites file if it exists """
        try:
            with open(self.filename) as file:
                for line in file:
                    name = line.strip()
                    if name != "":
                        self.names.append(name)
        except FileNotFoundError:
            pass  # No file yet meaning we start with an empty list

    def save(self):
        """ Write the favorites to the file, one name per line """
        with open(self.filename, "w") as file:
            for name in self.names:
                file.write(name + "\n")

    def find_one_station(self, text):
        """ Find the one station that matches the text

        Raises FavoritesError if the text matches more than one station
        """
        matches = self.database.search_by_name(text)
        if len(matches) == 1:
            return matches[0]

        # More than one match, so look for an exact name match
        for station in matches:
            if station.name.lower() == clean_text(text).lower():
                return station

        names = ", ".join(station.name for station in matches)
        raise FavoritesError(
            f"'{text}' matches more than one station: {names}. "
            "Please be more specific.")

    def add(self, text):
        """ Adds a station to the favorites and return it """
        station = self.find_one_station(text)
        if station.name in self.names:
            raise FavoritesError(f"{station.name} is already a favorite.")
        self.names.append(station.name)
        self.save()
        return station

    def remove(self, text):
        """ Removes a station from the favorites and return it """
        station = self.find_one_station(text)
        if station.name not in self.names:
            raise FavoritesError(f"{station.name} is not in your favorites.")
        self.names.remove(station.name)
        self.save()
        return station

    def get_stations(self):
        """ Return the favorite stations as a list, sorted by name """
        stations = []
        for name in sorted(self.names):
            stations.append(self.find_one_station(name))
        return stations