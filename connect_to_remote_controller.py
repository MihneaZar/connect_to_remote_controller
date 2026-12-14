from ConsoleListInterface import MenuInterface, cls, moveCursor
from backend._RemoteController import RemoteController 
from timeit import default_timer as timer
from readchar import readkey, key
from termcolor import colored
from threading import Thread
from tendo import singleton
from random import random
from time import sleep
from tqdm import tqdm
import cursor
import os

try:
    me = singleton.SingleInstance()
except singleton.SingleInstanceException:
    print(colored("Only one instance of the Remote Controller program can be run at a time.", "red"))
    quit()

WIDTH = 62
HEIGHT = 19

DIRECTIONS = {
    key.UP:    (-1,  0),
    key.DOWN:  ( 1,  0),
    key.LEFT:  ( 0, -1),
    key.RIGHT: ( 0,  1)
}

# map is a WIDTHxHEIGHT matrix, to make changing specific chars easier
map = [['┌'] + (WIDTH) * ['─'] + ['┐']] + [['│'] + (WIDTH) * [colored(' ', on_color='on_cyan')] + ['│'] for _ in range(HEIGHT)] + [['└'] + (WIDTH) * ['─'] + ['┘']]
player_x = WIDTH//2 + 1
player_y = HEIGHT//2 + 1


def move_player(speed):
    global player_x
    global player_y

    time_x = timer()
    time_y = timer()
    while not speed['stop']:
        moved = False
        try:
            if 1 / abs(speed['x']) < timer() - time_x:
                new_player_x = player_x + speed['x'] // abs(speed['x'])
                if not (1 <= new_player_x and new_player_x <= WIDTH):
                    continue
                
                moveCursor(player_y + 1, player_x + 1)
                print(colored(' ', 'green', 'on_cyan'))
                player_x = new_player_x

                player_x = min(max(1, player_x), WIDTH)

                errors()

                moveCursor(player_y + 1, player_x + 1)
                print(colored('o', 'green', 'on_cyan'))

                time_x = timer()

        except:
            pass

        try:
            if speed['y'] != 0 and 1 / abs(speed['y']) < timer() - time_y:
                new_player_y = player_y + speed['y'] // abs(speed['y'])
                if not (1 <= new_player_y and new_player_y <= HEIGHT):
                    continue
                
                moveCursor(player_y + 1, player_x + 1)
                print(colored(' ', 'green', 'on_cyan'))
                player_y = new_player_y

                player_y = min(max(1, player_y), HEIGHT)

                errors()

                moveCursor(player_y + 1, player_x + 1)
                print(colored('o', 'green', 'on_cyan'))

                time_y = timer()

        except:
            pass


def map_str():
    return '\n'.join([''.join(line) for line in map])


def errors():
    if random() < 0.01:
        connected = False
        while not connected:
            moveCursor(HEIGHT+4, 0)
            for _ in tqdm(range(100), colored("Attempting to re-establish connection", "yellow")):
                sleep(0.1)
                if 0.95 < random():
                    connected = True
                    break

            moveCursor(HEIGHT+4, 0)
            print(' ' * os.get_terminal_size()[0])

    else:
        sleep(random() * 0.5)


def play_game():
    cls()
    moveCursor(0, 0)

    map[player_y][player_x] = colored('o', 'green', 'on_cyan')

    speed = {
        'x': 0,
        'y': 0, 
        'stop': False 
    }

    move_thread = Thread(target=move_player, args=(speed, ))
    move_thread.start()

    print(map_str())
    while True:
        command = readkey()

        if command == key.ESC:
            speed['stop'] = True
            move_thread.join()
            break

        if command in DIRECTIONS:
            speed['x'] += DIRECTIONS[command][1]
            speed['y'] += DIRECTIONS[command][0]

            moveCursor(HEIGHT+4, 0)
            print(speed)


def main():
    # rc = RemoteController("test")

    screenScale = RemoteController.getScale()
    screenScale = (screenScale[0] - 3, screenScale[1] + 2) # arbitrary values so that the screen and map interfaces align
    
    menu = MenuInterface({"\nRemote Controller": {"Search": None, "Settings": {}, "Exit": None}}, limits={MenuInterface.BOTTOM: screenScale[0] + 5, MenuInterface.RIGHT: screenScale[1]}, 
                         submenuColor="white", optionColor="white", pointerColor="light_grey", bgColor="on_cyan", edgeColor="light_blue")

    menu.disableHelpPage()

    while True:
        path = menu.interactWithMenu()

        if not path:
            continue

        if path[0] == "Search":
            # menu.separateInteraction(function=play_game, startAtTop=True, printEdges=False)
            try:
                rc = menu.separateInteraction(function=lambda: RemoteController("testing"), startAtTop=True, printEdges=False)
            except (RemoteController.SectorLostError, RemoteController.NoRCFoundError, RemoteController.UserRefusalError):
                rc = None
                cursor.hide() # just in case remote controller showed it
                menu.printList()

        if path[0] in [key.ESC, key.BACKSPACE, "Exit"]:
            menu.exitInterface()
            return


if __name__=="__main__":
    main()