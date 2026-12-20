""" Custom exceptions for NYC Transit Explorer """

class StationNotFoundError(Exception):
    """ Raised when there are no matching stations to the one that is searched """
    

class LandmarkNotFoundError(Exception):
    """ Raised when a landmark is not matching with one in the landmarks file """
    

class InvalidLineError(Exception):
    """ Raised when a train line is not a single letter or number """
    
    
class FavoritesError(Exception): 
    """ Raised when a favorite cant be added or removed """
    