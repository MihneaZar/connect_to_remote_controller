from backend._RemoteController import RemoteController 
from ConsoleListInterface import MenuInterface
from termcolor import colored
from tendo import singleton
from readchar import key


# only allow one instance of this script to run at a time
try:
    me = singleton.SingleInstance()
except singleton.SingleInstanceException:
    print(colored("Only one instance of the Remote Controller program can be run at a time.", "red"))
    quit()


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
                menu.printList()
            else:
                # rc found and accepted by user, run protocol
                menu.separateInteraction(function=lambda: rc.run(), startAtTop=True, printEdges=False)
            finally:
                # update list of sector codes
                pass

        if path[0] in [key.ESC, key.BACKSPACE, "Exit"]:
            menu.exitInterface()
            return


if __name__=="__main__":
    main()