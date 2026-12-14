from ._sockets import get_socket_from_coords, send_bytes, recv_bytes # type: ignore
from ConsoleListInterface import moveCursor, cls
from time import sleep
from tqdm import tqdm


PING_SUCCESS = "ping successful" 
PING_FAIL    = "ping failed"

HAND_SUCCESS = "handshake successful"
HAND_FAIL    = "handshake failed"

# confirmed pings required for a successful handshake
HANDSHAKE_PINGS = 3
# no. of ping attempts to test connection
TEST_PINGS = 10

# try to ping device in given sector at given coords 
# will wait for {wait_for_response} seconds before checking response
def ping(sector_code, coords, wait_for_response=0.005, recv_r=None):
    socket = get_socket_from_coords(sector_code, coords)

    # send bytes and wait
    send_bytes("repeat", socket)
    sleep(wait_for_response)
    
    # answer received, ping succeeded
    if recv_bytes(socket, recv_r):
        return PING_SUCCESS

    # no answer, ping failed
    return PING_FAIL

# establish handshake to device in given sector at given coordinates 
def handshake(sector_code, coords, hand_r=0.4, attempt_no=''):
    print(f"Handshake attempt {attempt_no}")

    socket = get_socket_from_coords(sector_code, coords)

    # establish handshake through three successful pings
    for ping_no in range(HANDSHAKE_PINGS):
        ping_data = f"ping{ping_no + 1}"
        print(f"{ping_data}: ", end='', flush=True)
        send_bytes(ping_data, socket)
        sleep(0.5) # wait before checking response
        if not recv_bytes(socket, hand_r):
            print(PING_FAIL)
            return HAND_FAIL # bytes not received, handshake failed
        print(PING_SUCCESS)

    # all three pings are successful, handshake confirmed
    return HAND_SUCCESS

# test strength of connection and mttr to device in given sector at given coordinates
def test_connection(sector_code, coords):
    # no. of failed pings
    failed = 0
    # mttr value (in no. of attempts)
    mttr = 0

    # test connection with ten consecutive pings
    for _ in tqdm(range(TEST_PINGS), "Connection test", unit="ping"):
        if ping(sector_code, coords, 0.5, 0.25) == PING_FAIL:
            attempts = 1
            failed += 1

            moveCursor(2, 1)
            # testing reconnection with handshake
            # reconnection confirmed when handshake is successful
            while handshake(sector_code, coords, 0.2, attempts) == HAND_FAIL:
                attempts += 1
                moveCursor(3, 1)
                print(3 * (len("pingx: handshake successful") * ' ' + '\n'))
                moveCursor(2, 1)

            mttr += attempts
            
            moveCursor(1, 1)
            cls()

    if failed:
        mttr //= failed

    # return no. of failures and mttr value
    return (failed, mttr)
