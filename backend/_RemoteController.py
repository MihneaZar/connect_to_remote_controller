from ._connection import ping, handshake, test_connection, PING_SUCCESS, HAND_SUCCESS
from ConsoleListInterface import ConsoleListInterface, cls, moveCursor, waitForEnter
from ._data import read_data, write_data
from readchar import readkey, key
from termcolor import colored
from threading import Thread
from time import sleep
from tqdm import tqdm
import cursor
import queue

class RemoteController:
    """Class for the Remote Controller."""

    NO_RC = "no rc found"

    # scaling for the map interface 
    _HEIGHT_SCALE = 18
    _WIDTH_SCALE  = 60

    # min and max speed of RC
    _MIN_SPEED = -10
    _MAX_SPEED =  10

    # range of scanning for remote controllers
    _SCAN_RC_RANGE = 6

    # position for displaying information when map is printed
    _INFO_POS = _HEIGHT_SCALE + 4


    # for printing the map interface
    # map edges
    _TOP_LEFT     = colored('┌', "light_blue") 
    _TOP_RIGHT    = colored('┐', "light_blue")
    _BOTTOM_LEFT  = colored('└', "light_blue")
    _BOTTOM_RIGHT = colored('┘', "light_blue")
    _HORIZONTAL   = colored('─', "light_blue")
    _VERTICAL     = colored('│', "light_blue")

    # empty map elements
    _EMPTY       = colored(' ', on_color="on_cyan")
    _EMPTY_SCAN  = colored(' ', on_color="on_light_green")
    _EMPTY_FOUND = colored(' ', on_color="on_green")

    # map objects
    _RC_OBJ      = colored('╽', "blue", "on_cyan")
    _RC_OBJ_SCAN = colored('╽', "blue", "on_light_green")


    # printing status of remote controller
    _SPEEDX     = "speed_x"
    _SPEEDY     = "speed_y"
    _DISTANCE   = "distance"
    _CONNECTION = "connection" 
    _ACTIVE     = "active"
    _ERROR      = "error"

    # directions for moving up, down, left, and right
    _DIRECTIONS = {
        key.UP:    (-1,  0),
        key.DOWN:  ( 1,  0),
        key.LEFT:  ( 0, -1),
        key.RIGHT: ( 0,  1)
    }

    class SectorLostError(Exception):
        """Error for when a Remote Controller is being searched in a sector marked as lost."""

    class NoRCFoundError(Exception):
        """Error for when no Remote Controller is found in the given sector."""

    class UserRefusalError(Exception):
        """Error for when user refuses to utilise an inferior Remote Controller."""

    class UnknownDirectionError(Exception):
        """Error for unknown direction (for move-related arguments). Raise if argument is not one of key.UP/key.DOWN/key.LEFT/key.RIGHT."""

    class PrintQueueError(Exception):
        """Error for wrong format of self._printQueue info."""

    @staticmethod
    def getScale():
        """Get scale of map interface.
        
        Returns:
            (int, int): touple with scaling of height and width.

        """
        return ((RemoteController._HEIGHT_SCALE, RemoteController._WIDTH_SCALE))


    def __init__(self, sectorCode: str):
        """Searches for a Remote Controller in the provided sector.
        
        Args:
            sectorCode (str): code of sector in which to search for Remote Controller.

        Returns:
            A RemoteController object for if a sector controller is found,
            or None if search failed.

        """
        # reading existing data
        self._data = read_data()

        if sectorCode in self._data and self._data[sectorCode] is None:

            print("Sector already marked as lost.")
            print("Press enter to continue.")
            waitForEnter()

            raise self.SectorLostError

        self._sectorCode = sectorCode

        # uncomment for quick testing
        self._coords = (10, 10)
        self._connectionFailRate = 0.2
        self._MTTR = 2

        # cursor.hide() # menu interface should do it, but just in case

        # # print blank map
        # self._printMap()

        # moveCursor(self._INFO_POS, 0)
        # print('Scanning...')

        # # search sector in chuncks of size {_SCAN_RC_RANGE}x{_SCAN_RC_RANGE}
        # for x in range(1, self._HEIGHT_SCALE + 1, self._SCAN_RC_RANGE):
        #     for y in range(1, self._WIDTH_SCALE + 1, self._SCAN_RC_RANGE):
        #         self._coords = self._searchZone((x, y))

        #         # coordinates found, stop search
        #         if self._coords is not None:
        #             print(f"RC found in sector '{self._sectorCode}' at coordinates ({self._coords[0]}, {self._coords[1]})")
        #             break

        #     if self._coords is not None:
        #         break

        # if not self._coords:
        #     self._data[sectorCode] = None

        #     write_data(self._data)

        #     moveCursor(self._INFO_POS + 2, 0)
        #     print("No Remote Controller found. Sector marked as lost.")
        #     print("Press enter to continue.")
        #     waitForEnter()

        #     raise self.NoRCFoundError

        # print("Press enter to proceed with connection test.", end='', flush=True)
        # waitForEnter()

        # # test connection to remote controller
        # cls()
        # connectionInfo = test_connection(self._sectorCode, self._coords)
        # self._connectionFailRate = connectionInfo[0] / 10
        # self._MTTR = connectionInfo[1]
        # moveCursor(3, 1)
        # print(f"Connection strength: {100 - connectionInfo[0] * 10}%\nMTTR: {self._MTTR} attempt{'s' if self._MTTR != 1 else ''}\n")
        # print(f"Connection assesment: {self._assessConnection()}")
        # print("Continue with this Remote Controller? Selecting 'No' will mark sector as lost.")

        # rebindCommands = {command: None for command in ConsoleListInterface.getInternalCommands() if command not in [key.UP, key.DOWN, key.LEFT, key.RIGHT]}
        # _, choice = ConsoleListInterface(["Yes", "No"], [key.ENTER], limits={ConsoleListInterface.TOP: 8}, shownColumns=1, rebindCommands=rebindCommands, disableHelp=True, clearOnPrintList=False).interact()

        # if choice == 1:
        #     moveCursor(11, 1)
        #     print(f"Sector {self._sectorCode} marked as lost.")
        #     self._data[sectorCode] = None
        #     write_data(self._data)

        #     raise self.UserRefusalError


    def run(self):
        """Run Remote Controller protocol."""
        self._printMap()

        self._status = {
            self._DISTANCE: 0,
            self._CONNECTION: self._ACTIVE
        }

        # set to False to stop all threads from running
        self._keepRunning = True

        # printQueue structure: ((x, y), text, onMap=True), where x and y are the position for moveCursor and text is text to be printed
        # if True, onMap will add 1 to x and 1 to y, to print in the correct position on the map interface 
        self._printQueue = queue.Queue(maxsize=1)
        self._threads = [Thread(target=self._printThread)]

        # start all threads
        for thread in self._threads:
            thread.start()

        self._scanCoords = self._coords

        self._addToPrintQueue(self._scanCoords, self._RC_OBJ_SCAN)
        self._addToPrintQueue((self._INFO_POS + 1, 1), str(self._status), False)

        while True:
            try:
                command = readkey()
            # ignoring ctrl+c interrupt
            except KeyboardInterrupt:
                command = key.CTRL_C

            if command == key.ESC:
                # tell all threads to stop running
                self._keepRunning = False
                # wait for all threads to finish
                for thread in self._threads:
                    thread.join()
                break

            if command in self._DIRECTIONS:
                if self._scanCoords == self._coords:
                    obj = self._RC_OBJ
                else:
                    obj = self._EMPTY
                self._addToPrintQueue(self._scanCoords, obj)
                self._scanCoords = self._newPos(command, self._scanCoords)
                if self._scanCoords == self._coords:
                    obj = self._RC_OBJ_SCAN
                else:
                    obj = self._EMPTY_SCAN
                self._addToPrintQueue(self._scanCoords, obj)

                self._status[self._DISTANCE] = abs(self._scanCoords[0] - self._coords[0]) + abs(self._scanCoords[1] - self._coords[1])
                self._addToPrintQueue((self._INFO_POS + 1, 1), str(self._status) + 3 * ' ', False) # empty spaces to avoid double '}'


    def _printMap(self):
        """Function that prints the map edges and background."""
        cls()
        moveCursor(0, 0)

        # top edge
        print(self._TOP_LEFT + self._WIDTH_SCALE * self._HORIZONTAL + self._TOP_RIGHT)

        # horizontal edges and background
        for _ in range(self._HEIGHT_SCALE):
            print(self._VERTICAL + self._WIDTH_SCALE * self._EMPTY + self._VERTICAL)

        # bottom edge
        print(self._BOTTOM_LEFT + self._WIDTH_SCALE * self._HORIZONTAL + self._BOTTOM_RIGHT, end='', flush=True)

    def _searchZone(self, coords: tuple[int, int]):
        """Search zone starting at given coordinates in the sector for a Remote Controller.

        Args:
            coords ((int, int)): start coordinates of scan.

        Returns:
            (int, int): coordinates of found Remote Controller if search is successful, otherwse None.
        
        """

        # print scan area
        for pos in range(1, self._SCAN_RC_RANGE + 1):
            moveCursor(coords[0] + pos, coords[1] + 1)
            print(self._SCAN_RC_RANGE * self._EMPTY_SCAN)

        # search in scan area
        for rcx in range(coords[0], coords[0] + self._SCAN_RC_RANGE):
            for rcy in range(coords[1], coords[1] + self._SCAN_RC_RANGE):
                # print current coordinates being checked
                moveCursor(self._INFO_POS + 1, 0)
                print(str({"scan_x": rcx, "scan_y": rcy}) + ' ') # extra space to clear previous output

                # first, check ping response
                if ping(self._sectorCode, (rcx, rcy)) == PING_SUCCESS:
                    # print coordinates of ping and highlight on map interface

                    moveCursor(rcx + 1, rcy + 1)
                    print(self._EMPTY_FOUND)

                    moveCursor(self._INFO_POS + 2, 0)

                    # attempt connection handshake 
                    if handshake(self._sectorCode, (rcx, rcy)) == HAND_SUCCESS:
                        
                        # connection established, return coordinates
                        return (rcx, rcy)
                    else:
                        # clear highlight
                        moveCursor(rcx + 1, rcy + 1)
                        print(self._EMPTY_SCAN)

                        # # clear handshake output
                        moveCursor(self._INFO_POS + 2, 0)
                        print(' ' * len("Handshake attempt") + 3 * ('\n' + ' ' * len("pingx: ping successful")))

        # clear scan area
        for pos in range(1, self._SCAN_RC_RANGE + 1):
            moveCursor(coords[0] + pos, coords[1] + 1)
            print(self._SCAN_RC_RANGE * self._EMPTY)

        return None

    def _assessConnection(self):
        """Asses quality of Remote Controller based on connection strength and MTTR.
        
        Returns:
            str: assessment of RC (stable, fair, or weak).

        """

        if self._connectionFailRate <= 0.2 and self._MTTR <= 2:
            return colored("stable", "green")
        if self._connectionFailRate <= 0.4 and self._MTTR <= 4:
            return colored("fair", "yellow")
        return colored("weak", "red")


    def _newPos(self, direction: str, coords: tuple[int, int] = None):
        """Calculate new position of entity when moving in given direction, obviously remaining within map bounds. 
        Coordinates are 1 to RemoteController._HEIGHT_SCALE for x axis and 1 to _WIDTH_SCALE for y axis (right bounds included).

        Args:
            direction (str): direction of movement, one of key.UP/key.DOWN/key.LEFT/key.RIGHT. 
                             Otherwise method will raise RemoteController.UnknownDirectionError.

            coords ((int, int)): current coordinates of entity. If None, will use self._coords (coordinates of this RC).

        Returns:
            (int, int): the tuple of the two new coordinates.

        """
        # raise error if unknown direction
        if direction not in self._DIRECTIONS:
            raise self.UnknownDirectionError

        # no coords provided, using coords of this RC
        if coords is None:
            coords = self._coords

        # calculate new position based on direction
        x = coords[0] + self._DIRECTIONS[direction][0]
        y = coords[1] + self._DIRECTIONS[direction][1]

        # limit x and y to bounds of map
        x = min(max(x, 1), self._HEIGHT_SCALE)
        y = min(max(y, 1), self._WIDTH_SCALE)

        # return new coords
        return (x, y)

    def _addToPrintQueue(self, pos: tuple[int, int], chars: str, onMap: bool = True):
        """Add element to self._printQueue.
        
        Args:
            pos ((int, int)): position in the console to print at.
            chars (str): character string to print at given position.
            onMap (bool): whether printing to the map interface (to position correctly on the map).
        
        """
        if onMap:
            pos = (pos[0] + 1, pos[1] + 1)

        self._printQueue.put((pos, chars))


    def _printThread(self):
        """Run the printing Thread for the map interface."""

        while self._keepRunning:
            try:
                printInfo = self._printQueue.get(block=False)
            except queue.Empty:
                pass
            else:
                try: 
                    x = printInfo[0][0]
                    y = printInfo[0][1]
                    text = printInfo[1]

                    moveCursor(x, y)
                    print(text, end='', flush=True)
                except:
                    raise self.PrintQueueError
