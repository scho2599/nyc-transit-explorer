""" Station Database class: loads station data, searches, and filters """

import csv
import re
from station import Station, Landmark
from errors import StationNotFoundError, LandmarkNotFoundError, InvalidLineError

def clean_text(text):
    """ Removes any extra spaces from user inputed text """
    return re.sub(r"\s+", " ", text).strip()

def clean_line(text):
    """ Check that text is a valid train line and return it in caps """
    text = text.strip()
    if not re.fullmatch(r"[A-Za-z0-9]", text):
        raise InvalidLineError(f"'{text}' is not a valid line. Please use one letter or number ie. A or 7. ")
    return text.upper()
    

class StationDatabase:
    """ Holds all the stations and landmarks and lets you search for them """

    def __init__(self, stations_file, landmarks_file):
        """ Loads the stations and landmarks from two CSV files """
        self.stations = []
        self.landmarks = {}
        self.load_stations(stations_file)
        self.load_landmarks(landmarks_file)

    def load_stations(self, filename):
        """ Reads the stations CSV file and fills te stations list """
        with open(filename) as file:
            reader = csv.DictReader(file)
            for row in reader:
                lines = re.findall(r"[A-Za-z0-9]", row["lines"])
                accessible = row["accessible"] == "yes"
                station = Station(row["name"], row["borough"], lines,
                                  row["latitude"], row["longitude"], accessible)
                self.stations.append(station)

    def load_landmarks(self, filename):
        """ Reads the landmarks CSV file and fills the landmarks dictionary """
        with open(filename) as file:
            reader = csv.DictReader(file)
            for row in reader:
                landmark = Landmark(row["name"], row["borough"],
                                    row["latitude"], row["longitude"])
                self.landmarks[row["name"].lower()] = landmark

    def search_by_name(self, text):
        """ Returns a list of stations that have name which contains the text 
        Raises StationNotFoundError if nothing matches
        """
        text = clean_text(text)
        if text == "":
            raise StationNotFoundError("Please type part of a station name.")

        results = []
        for station in self.stations:
            if text.lower() in station.name.lower():
                results.append(station)

        if len(results) == 0:
            raise StationNotFoundError(f"No station found matching '{text}'.")
        return results

    def search_by_line(self, line):
        """ Return a list of stations that are served by the entered line

        Raises InvalidLineError if the line is not one letter or number
        Raises StationNotFoundError if no station is on that line
        """
        line = clean_line(line)

        results = []
        for station in self.stations:
            if station.serves_line(line):
                results.append(station)

        if len(results) == 0:
            raise StationNotFoundError(f"No stations found on the {line} line.")
        return results
        
    def find_landmark(self, name):
        """ Returns the landmark/s with this name, or None if there isn't one matching 
        Raises LandmarkNotFoundError if there isnt a matching one """
        name = clean_text(name).lower()
        if name not in self.landmarks:
            raise LandmarkNotFoundError(f"Landmark '{name}' was not found.")
        return self.landmarks[name]

    def nearest_stations(self, landmark_name, count=1):
        """ Return the closest stations to a landmark

        The results are a list of (station, distance) pairs, closest first
        Raises LandmarkNotFoundError if the landmark is not found
        Raises ValueError if count is less than 1
        """
        if count < 1:
            raise ValueError("Count must be at least 1.")

        landmark = self.find_landmark(landmark_name)

        pairs = []
        for station in self.stations:
            distance = station.distance_to(landmark)
            pairs.append((station, distance))

        pairs.sort(key=get_distance)
        return pairs[:count]

def get_distance(pair):
    """ Returns the distance from a (station, distance) pair, used for sorting """
    return pair[1]