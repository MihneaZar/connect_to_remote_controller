from backend._connection import ping, handshake, PING_SUCCESS, HAND_SUCCESS # type: ignore
from numpy import arange, sin, cos
from tqdm import tqdm

class RemoteController:
    """Class for the Remote Controller.
    
    """

    # full range of latitude
    _LAT_RANGE = (-90, 90)
    _LAT_DIFF  = 180
    # full range of longitude
    _LONG_RANGE = (0, 360)
    _LONG_DIFF  = 360

    # RC search range increment (in % of total latitude/longitude)
    _SEARCH_RANGE_INC = 1
    # RC search radius increment (in degrees)
    _SEARCH_RADIUS_INC = 5.0
    # precisison of RC search, in no. of decimals
    _SEARCH_PRECISION = 2

    # scaling for the map interface 
    _WIDTH_SCALE  = 13
    _HEIGHT_SCALE = 5

    def __init__(self, searchCoords: tuple[float, float], searchRange: float = 5.0):
        """Searches for Remote Controller in the provided search area and establishes connection.
        The larger the search area, the more likely to find a Remote Controller. 
        However, search time increases exponentially with searchRange. 
        
        Args:
            searchCoords ((float, float)): central coordinates (latitude and longitude) for the search.
            searchRange (float): relative range for the search (in % of total planet latitude and longitude).

        Returns:
            A RemoteController object for the controller found if successful,
            or None if search failed.

        """

        # rounding range to set precision
        searchRange = round(searchRange, self._SEARCH_PRECISION)

        rcFound = False

        # range search for latitude and longitude, whilst remaining in the valid full range
        latSearch  = (max(searchCoords[0] - searchRange * self._LAT_DIFF / 100, self._LAT_RANGE[0]), min(searchCoords[0] + searchRange * self._LAT_DIFF, self._LAT_RANGE[1]))
        longSearch = (max(searchCoords[1] - searchRange * self._LONG_DIFF / 100, self._LONG_RANGE[0]), min(searchCoords[1] + searchRange * self._LONG_DIFF, self._LONG_RANGE[1]))

        for lat in tqdm(arange(latSearch[0], latSearch[1], self._SEARCH_RANGE_INC)):
            for long in arange(longSearch[0], longSearch[1], self._SEARCH_RANGE_INC):
                rcCoords = (lat, long)

                # ping successful, attempt handshake
                if ping(rcCoords) == PING_SUCCESS:
                    print(f"\nRC found at {rcCoords[0]:{self._SEARCH_PRECISION}};{rcCoords[1]:{self._SEARCH_PRECISION}}.")
                    if handshake(rcCoords) == HAND_SUCCESS:
                        self._coords = rcCoords
                        rcFound = True
                        break

            if rcFound:
                break

        # # console interface size of map based on range of controller
        # self._mapWidth  = int(range * self._WIDTH_SCALE)
        # self._mapHeight = int(range * self._HEIGHT_SCALE)

        # self._name = 
