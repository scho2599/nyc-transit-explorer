""" Logging Station Database: a Station Database that records each search """

from station_database import StationDatabase

class LoggingStationDatabase(StationDatabase):
    """ A StationDatabase that remembers every search made in a session """

    def __init__(self, stations_file, landmarks_file):
        """ Sets up the database and starts it with an empty log """
        self.log = []
        super().__init__(stations_file, landmarks_file)

    def search_by_name(self, text):
        """ Search by name and record the search in the log """
        results = super().search_by_name(text)
        self.log.append(f'Searched stations by name: "{text}" ({len(results)} found)')
        return results

    def search_by_line(self, line):
        """ Search by line and record the search in the log """
        results = super().search_by_line(line)
        self.log.append(f"Searched stations by line: {line} ({len(results)} found)")
        return results

    def nearest_stations(self, landmark_name, count=1):
        """ Finds the nearest stations and record the search in the log """
        results = super().nearest_stations(landmark_name, count)
        closest = results[0][0].name
        self.log.append(f'Searched nearest stations to "{landmark_name}" (closest: {closest})')
        return results

    def get_summary(self):
        """ Returns a text summary of all the searches made so far """
        if len(self.log) == 0:
            return "No searches were made this session."

        lines = [f"Searches this session: {len(self.log)}"]
        number = 1
        for entry in self.log:
            lines.append(f"  {number}. {entry}")
            number = number + 1
        return "\n".join(lines)