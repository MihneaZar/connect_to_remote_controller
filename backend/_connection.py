from backend._sockets import get_socket_from_coords, send_bytes, recv_bytes # type: ignore
from timeit import default_timer as timer
from time import sleep


PING_SUCCESS = "ping successful" 
PING_FAIL    = "ping failed"

HAND_SUCCESS = "handshake successful"
HAND_FAIL    = "handshake failed"

# try to ping device in given sector at given coords 
# will wait for {wait_for_response} seconds before checking response
def ping(sector_code, coords, wait_for_response=0.005):
    socket = get_socket_from_coords(sector_code, coords)

    # send bytes and wait
    send_bytes("repeat", socket)
    sleep(wait_for_response)
    
    # answer received, ping succeeded
    if recv_bytes(socket) == str(socket):
        return PING_SUCCESS

    # no answer, ping failed
    return PING_FAIL

# establish handshake to device in given sector at given coordinates 
def handshake(sector_code, coords):
    print("Handshake attempt")

    socket = get_socket_from_coords(sector_code, coords)

    # establish handshake through three successful pings
    for ping_no in range(3):
        ping_data = f"ping{ping_no + 1}"
        print(f"{ping_data}: ", end='', flush=True)
        send_bytes(ping_data, socket)
        sleep(0.5) # wait before checking response
        if not recv_bytes(socket, 0.4):
            print(PING_FAIL)
            return HAND_FAIL # bytes not received, handshake failed
        print(PING_SUCCESS)

    # all three pings are successful, handshake confirmed
    return HAND_SUCCESS