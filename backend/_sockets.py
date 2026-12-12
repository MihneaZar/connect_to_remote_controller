from numpy.random import rand


RECV_FAIL_RATE = 0.99

# get socket for the respective coordinates
def get_socket_from_coords(coords):
    return int(coords[0] + coords[1])

# send byte data through given socket
def send_bytes(bytes, socket):
    pass

# read data buffer of socket
def recv_bytes(socket, recv_r=RECV_FAIL_RATE):
    if rand() < recv_r:
        return None
    else:
        return str(socket)