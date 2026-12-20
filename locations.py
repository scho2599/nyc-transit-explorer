""" Base Location class and distance caluclations for NYC Transit Explorer """

import math

EARTH_RADIUS_MILES = 3958.8

def haversine_miles(lat1, lon1, lat2, lon2):
    """ Returns the distance (in miles) betweem two latitude/longitude points
    
    Args:
        lat1: Latitude of the first point in degrees
        lon1: Longitude of the first point in degrees
        lat2: Latitude of the second point in degrees
        lon2: Longitude of the second point in degrees
    
    Returns: 
        The distance between the points in miles, as a float
    """
    
    lat1, lon1, lat2, lon2 = map(math.radians, [lat1, lon1, lat2, lon2])
    d_lat = lat2 - lat1
    d_lon = lon2 - lon1
    a = (math.sin(d_lat / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * 
         math.sin(d_lon / 2) ** 2)
    c = 2 * math.asin(math.sqrt(a))
    
    return EARTH_RADIUS_MILES * c

class Location:
    """ A named place on the map with a latitude and longitude attached

    Station and Landmark both inherit from this class

    Attributes:
        name: The name of the place
        latitude: Latitude in degrees as a float
        longitude: Longitude in degrees as a float
    """

    def __init__(self, name, latitude, longitude):
        """ Create a location

        Args:
            name: The name of the place
            latitude: Latitude in degrees (a number or numeric string)
            longitude: Longitude in degrees (a number or numeric string)
        """
        self.name = name
        self.latitude = float(latitude)
        self.longitude = float(longitude)

    def distance_to(self, other):
        """ Return the distance in miles from this location to another

        Args:
            other: Another location (or a Station or Landmark)

        Returns:
            The distance in miles as a float
        """
        return haversine_miles(self.latitude, self.longitude,
                               other.latitude, other.longitude)

    def __str__(self):
        """ Return a readable description of the location """
        return f"{self.name} ({self.latitude}, {self.longitude})"