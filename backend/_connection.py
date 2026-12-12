from backend._sockets import get_socket_from_coords, send_bytes, recv_bytes # type: ignore
from timeit import default_timer as timer
from time import sleep


PING_SUCCESS = "ping successful" 
PING_FAIL    = "ping failed"

HAND_SUCCESS = "handshake successful"
HAND_FAIL    = "handshake failed"

# try to ping device at given coords 
# will wait for {wait_for_response} seconds before checking response
def ping(coords, wait_for_response=0.01):
    socket = get_socket_from_coords(coords)

    # send bytes and wait
    send_bytes("repeat", socket)
    sleep(wait_for_response)
    
    # answer received, ping succeeded
    if recv_bytes(socket) == str(socket):
        return PING_SUCCESS

    # no answer, ping failed
    return PING_FAIL

# establish handshake at given coordinates 
def handshake(coords):
    print("Handshake attempt")

    socket = get_socket_from_coords(coords)

    # establish handshake through three successful pings
    for ping_no in range(3):
        print(f"Ping {ping_no + 1}: ", end='', flush=True)
        send_bytes(f"test{ping_no + 1}", socket)
        sleep(0.1) # wait before checking response
        if not recv_bytes(socket, 0.1):
            print(PING_FAIL)
            return HAND_FAIL # bytes not received, handshake failed
        print(PING_SUCCESS)

    # all three pings are successful, handshake confirmed
    return HAND_SUCCESS