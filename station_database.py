""" Station Database class: loads station data, searches, and filters """

import csv
from station import Station, Landmark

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
                lines = row["lines"].split()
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
        """ Returns a list of stations that have name which contains the text """
        results = []
        for station in self.stations:
            if text.lower() in station.name.lower():
                results.append(station)
        return results

    def search_by_line(self, line):
        """ Return a list of stations that are served by the entered lines """
        results = []
        for station in self.stations:
            if station.serves_line(line):
                results.append(station)
        return results

    def find_landmark(self, name):
        """ Returns the landmark/s with this name, or None if there isn't one matching """
        return self.landmarks.get(name.lower())

    def nearest_stations(self, landmark_name, count=1):
        """ Return the closest stations to a landmark 

        The results a list of (station, distance) pairs the closest comes first
        Will also Return as None if the landmark is not found
        """
        landmark = self.find_landmark(landmark_name)
        if landmark is None:
            return None

        pairs = []
        for station in self.stations:
            distance = station.distance_to(landmark)
            pairs.append((station, distance))

        pairs.sort(key=get_distance)
        return pairs[:count]

def get_distance(pair):
    """ Returns the distance from a (station, distance) pair, used for sorting """
    return pair[1]