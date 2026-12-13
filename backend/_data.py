from termcolor import colored
from hashlib import sha256
from pathlib import Path
from time import sleep
import shutil
import json
import os


HASH = sha256(b'hash').hexdigest()[:4]

NEXT_DIR = '\\'
HOMEPATH = str(Path.home()).replace('/', NEXT_DIR)
if HOMEPATH[-1] == NEXT_DIR:
    HOMEPATH = HOMEPATH[:-1]
username = HOMEPATH[HOMEPATH.rfind(NEXT_DIR) + 1:]
DATAFILE = f"{HOMEPATH}\\{sha256(username.encode()).hexdigest()[:4]}.rcd"

def read_data():
    if not os.path.exists(DATAFILE):
        data = {}
    else:
        with open(DATAFILE) as file:
            data = json.load(file)

        data_hash = data[HASH]
        del data[HASH]

        # attempt at data corruption
        if data_hash != sha256(str(data).encode()).hexdigest():
            print(colored("Illegal data modification. Purging user data", "red"), end='', flush=True)
            for _ in range(3):
                print(colored('.', 'red'), end='', flush=True)
                sleep(0.5)

            homedir = os.path.dirname(os.path.realpath(__file__))
            os.chdir(f"{homedir}\\..")
            dirname = os.getcwd().replace('/', NEXT_DIR)
            if dirname[-1] == NEXT_DIR:
                dirname = dirname[:-1]
            dirname = dirname[dirname.rfind(NEXT_DIR) + 1:]
            os.chdir('..')
            homedir = os.getcwd()
            if homedir[-1] != NEXT_DIR:
                homedir += NEXT_DIR

            shutil.rmtree(homedir + dirname)

            quit()
        
    return data

def write_data(data):
    data.update({HASH: sha256(str(data).encode()).hexdigest()})
    with open(DATAFILE, 'w') as file:
        json.dump(data, file)