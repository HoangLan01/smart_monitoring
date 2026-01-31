__author__ = 'osb holding jsc'

import socket
import json, os, logging
_basedir = None
try:
    basedir = os.path.abspath(os.path.dirname(__file__))
except:
    basedir = os.getcwd()
logfilename = os.path.join(basedir, 'x.log')

logger = logging.getLogger()
logger.setLevel(logging.DEBUG)
fh = logging.FileHandler(logfilename)
logger.addHandler(fh)

if __name__ == '__main__':
    UDP_IP = "0.0.0.0"
    UDP_PORT = 6001
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.bind((UDP_IP, UDP_PORT))
    while True:
        data, addr = sock.recvfrom(4096)
        isHello = False
        try:
            _str = data.decode('utf-8').lower()
            print(_str)
            if _str.find('hello')>=0:
                isHello = True
                print('----------------------------------------------')
                print('Hello. Receive test. Msg is "{}"'.format(_str))
                print('----------------------------------------------')

        except:
            pass
        if not isHello:
            try:
                params = json.loads(data.decode())
                print(params)
            except Exception as e:
                print(data)
                # print(msgBuff.payload)
                if hasattr(e, 'message'):
                    t_msg = str(e.message)
                else:
                    t_msg = str(e)
                print(t_msg)
