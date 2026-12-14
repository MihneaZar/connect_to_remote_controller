from numpy.random import rand


RECV_FAIL_RATE = 0.99

# get socket for the coords in sector
def get_socket_from_coords(sector_code, coords):
    return len(sector_code) + coords[0] * coords[1]

# send byte data through given socket
def send_bytes(bytes, socket):
    pass

# read data buffer of socket
def recv_bytes(socket, recv_r):
    if recv_r is None:
        recv_r = RECV_FAIL_RATE

    if rand() < recv_r:
        return None
    else:
        return str(socket)