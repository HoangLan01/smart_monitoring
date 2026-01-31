import socket
import json
from libs.kingsat.UDPmsgs import oneRecord

if __name__ == '__main__':
    UDP_IP = "0.0.0.0"
    UDP_PORT = 6000
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.bind((UDP_IP, UDP_PORT))
    while True:
        data, addr = sock.recvfrom(4096)
        try:
            params = oneRecord(data)
            # print(params)
            print(json.dumps(params, sort_keys=True, indent=4))
            # params = decode(bytes(bytearray(decrypt(list(data)))))
            # print(params)
        except Exception as e:
            # print(msgBuff.payload)
            if hasattr(e, 'message'):
                t_msg = str(e.message)
            else:
                t_msg = str(e)
            print(t_msg)