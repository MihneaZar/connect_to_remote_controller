from termcolor import colored
import sys
import os


HOMEPATH = os.path.dirname(os.path.realpath(__file__))
DATAPATH = f"{HOMEPATH}/data"

if not os.path.exists(DATAPATH):
    os.mkdir(DATAPATH)

sys.stderr = open(f'{DATAPATH}/errors.txt', "a")


def main():
    if not os.path.exists(f"{DATAPATH}/.pass"):
        print(colored("\nPassword generated.\n", 'yellow'))

        with open(f"{DATAPATH}/.pass", 'w') as file:
            file.write("test")

        return
    
    


if __name__=="__main__":
    main()