""" Station and Landmark classes (subclasses of Location) """

from locations import Location

class Station(Location):
    """ A subway station, a location featuring extra train details

    Attributes:
        borough: The borough the station is in (This just means Manhattan, Queens, etc)
        lines: A set of the subway lines the station serves (A, B, C, etc)
        accessible: True if the station is wheelchair accessible (has elevators at the rear)
    """
    
    def __init__(self, name, borough, lines, latitude, longitude, accessible):
        """ Creates a station

        Args:
            name: The name of the station
            borough: The borough the station resides in 
            lines: A list of line names accessible in the station
            latitude: Latitude in degrees
            longitude: Longitude in degrees
            accessible: True if wheelchair accessible, otherwise False
        """
        
        super().__init__(name, latitude, longitude)
        self.borough = borough
        self.lines = set(lines)
        self.accessible = accessible

    def serves_line(self, line):
        """ Returns True if this station is served by the given line 

        Args:
            line: A line name such as "A" or "7". Case does not matter 
        """
        return line.upper() in self.lines

    def __str__(self):
        """ Returns a readable description of the station"""
        lines_text = " ".join(sorted(self.lines))
        access_text = "accessible" if self.accessible else "not accessible"
        return f"{self.name} ({self.borough}) - Lines: {lines_text} - {access_text}"


class Landmark(Location):
    """ A famous place in the city, a Location within a borough

    Attributes:
        borough: The borough the landmark is in
    """

    def __init__(self, name, borough, latitude, longitude):
        """ Creates a Landmark

        Args:
            name: The name of the landmark
            borough: The name of the borough
            latitude: Latitude in degrees
            longitude: Longitude in degrees
        """
        super().__init__(name, latitude, longitude)
        self.borough = borough

    def __str__(self):
        """ Returns a readable description of the landmark"""
        return f"{self.name} ({self.borough})"