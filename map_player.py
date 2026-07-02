from ConsoleListInterface import cls, moveCursor
from threading import Thread
from readchar import readkey, key
from termcolor import colored
from timeit import default_timer as timer
from time import sleep
from random import random
from tqdm import tqdm 
import cursor
import os


# SCREEN_SIZE = (105, 25)
WIDTH = 65
HEIGHT = 15

DIRECTIONS = {
    key.UP:    (-1,  0),
    key.DOWN:  ( 1,  0),
    key.LEFT:  ( 0, -1),
    key.RIGHT: ( 0,  1)
}

# map is a WIDTHxHEIGHT matrix, to make changing specific chars easier
map = [['┌'] + WIDTH * ['─'] + ['┐']] + [['│'] + WIDTH * [colored(' ', on_color='on_cyan')] + ['│'] for _ in range(HEIGHT)] + [['└'] + WIDTH * ['─'] + ['┘']]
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
                
                # map[player_y][player_x] = colored(' ', 'green', 'on_cyan')
                moveCursor(player_y + 1, player_x + 1)
                print(colored(' ', 'green', 'on_cyan'))
                player_x = new_player_x

                player_x = min(max(1, player_x), WIDTH)

                errors()

                # map[player_y][player_x] = colored('o', 'green', 'on_cyan')
                moveCursor(player_y + 1, player_x + 1)
                print(colored('o', 'green', 'on_cyan'))

                time_x = timer()

                # print_map()
                # print(speed)
        except:
            pass

        try:
            if speed['y'] != 0 and 1 / abs(speed['y']) < timer() - time_y:
                new_player_y = player_y + speed['y'] // abs(speed['y'])
                if not (1 <= new_player_y and new_player_y <= HEIGHT):
                    continue
                
                # map[player_y][player_x] = colored(' ', 'green', 'on_cyan')
                moveCursor(player_y + 1, player_x + 1)
                print(colored(' ', 'green', 'on_cyan'))
                player_y = new_player_y

                player_y = min(max(1, player_y), HEIGHT)

                errors()

                # map[player_y][player_x] = colored('o', 'green', 'on_cyan')
                moveCursor(player_y + 1, player_x + 1)
                print(colored('o', 'green', 'on_cyan'))

                time_y = timer()

                # print_map()
                # print(speed)
        except:
            pass


def print_map(errors=True):
    cls()
    if errors:
        if random() < 0.1:
            connected = False
            while not connected:
                for _ in tqdm(range(100), colored("Attempting to re-establish connection", "yellow")):
                    sleep(0.1)
                    if 0.95 < random():
                        connected = True
                        break

            cls()
        else:
            sleep(random() * 0.5)

    print('\n'.join([''.join(line) for line in map]))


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


def main():
    cursor.hide()

    map[player_y][player_x] = colored('o', 'green', 'on_cyan')

    speed = {
        'x': 0,
        'y': 0, 
        'stop': False 
    }

    move_thread = Thread(target=move_player, args=(speed, ))
    move_thread.start()

    print_map(errors=False)
    while True:
        command = readkey()

        if command == key.ESC:
            speed['stop'] = True
            move_thread.join()
            break

        if command in DIRECTIONS:
            speed['x'] += DIRECTIONS[command][1]
            speed['y'] += DIRECTIONS[command][0]

            moveCursor(HEIGHT+3, 0)
            print(speed)

            # map[player_y][player_x] = colored(' ', 'green', 'on_cyan')
            # # moveCursor(player_y + 1, player_x + 1)
            # # print(colored(' ', 'green', 'on_cyan'))

            # player_x += DIRECTIONS[command][1]
            # player_y += DIRECTIONS[command][0]

            # player_x = min(max(1, player_x), WIDTH)
            # player_y = min(max(1, player_y), HEIGHT)

            # map[player_y][player_x] = colored('o', 'green', 'on_cyan')
            # # moveCursor(player_y + 1, player_x + 1)
            # # print(colored('o', 'green', 'on_cyan'))

            # cls()
            # print_map()


if __name__=="__main__":
    main()