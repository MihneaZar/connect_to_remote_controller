from hashlib import sha256
from pathlib import Path
import json


HASH = sha256(b'hash').hexdigest()[:4]

NEXT_DIR = '\\'
HOMEPATH = str(Path.home()).replace('/', NEXT_DIR)
if HOMEPATH[-1] == NEXT_DIR:
    HOMEPATH = HOMEPATH[:-1]
username = HOMEPATH[HOMEPATH.rfind(NEXT_DIR) + 1:]
DATAFILE = f"{HOMEPATH}\\{sha256(username.encode()).hexdigest()[:4]}.rcd"

def read_data():
    if not Path.exists(DATAFILE):
        data = {}
    else:
        with open(DATAFILE) as file:
            data = json.load(file)

        data_hash = data[HASH]
        del data[HASH]

        # attempt at data corruption
        if data_hash != sha256(str(data).encode()).hexdigest():
            pass
            
    return data

def write_data(data):
    data.update({HASH: sha256(str(data).encode()).hexdigest()})
    with open(DATAFILE, 'w') as file:
        json.dump(data, file)