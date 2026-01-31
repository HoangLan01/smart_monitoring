__author__ = 'osb holding jsc'

import socket
import json, os, logging
from paho.mqtt import client as mqtt_client
import uuid
import datetime
import zlib
from geojson import Point

import os
from libs.cloudCameras import MIME_types, oEventID
from libs.cloudCameras.mgFiles import mgFileSave, mgCompanyFind
from libs.functions import GetDistanceAndBeaing
from libs.pico import oPicoEventGetMg, mgGetPicoLastLocation, mgPicoFind


_basedir = None
try:
    basedir = os.path.abspath(os.path.dirname(__file__))
except:
    basedir = os.getcwd()

logfilename = os.path.join(basedir, '/var/log/seacom/seacomPicoEvents.log')
logger = logging.getLogger()
logger.setLevel(logging.DEBUG)
fh = logging.FileHandler(logfilename)
formatter = logging.Formatter("%(asctime)s %(levelname)s %(message)s", "%Y-%m-%d %H:%M:%S")
fh.setFormatter(formatter)
logger.addHandler(fh)

mgs = oPicoEventGetMg()
# broker = '113.161.141.78'
# port = 41883
broker = '127.0.0.1'
port = 1883

topic = None
# client_id = f'subscribe-{random.randint(0, 100)}'
import uuid
client_id = str(uuid.uuid4())
username = 'admin'
password = 'qaz!@#WSX'

flag_connected = 0
def on_disconnect(client, userdata, rc):
    global flag_connected
    flag_connected = 0
    print("client disconnected ok")

def on_connect(client, userdata, flags, rc):
    global flag_connected
    if rc == 0:
        flag_connected = 1
        print("Connected to MQTT Broker!")
    else:
        print("Failed to connect, return code %d\n", rc)

def on_publish(client,userdata,result):             #create function for callback
    print("data published \n")
    pass

def sendGNSS(gnss_topic = None, msg = None):
    if gnss_topic is None:
        return None
    try:
        global client_id
        client = mqtt_client.Client(client_id)
        client.username_pw_set(username, password)
        client.on_publish = on_publish   
        client.on_connect = on_connect
        client.on_disconnect = on_disconnect
        client.connect(broker, port)
        result = client.publish(gnss_topic+'/'+str(uuid.uuid4()), msg)
        status = result[0]
        if status == 0:
            logging.info('send')
            print('send')
        else:
            logging.info(f"Failed to send message to topic {topic}")
            print(f"Failed to send message to topic {topic}")
        client.disconnect()
    except Exception as e:
        # print(msgBuff.payload)
        if hasattr(e, 'message'):
            t_msg = str(e.message)
        else:
            t_msg = str(e)
        print('error', t_msg)
    pass


def udp_listen(conn):
    while True:
        data, addr = conn.recvfrom(4096)
        isHello = False
        try:
            _str = data.decode('utf-8').lower()
            print(_str)
            if _str.find('hello')>=0:
                isHello = True
                print('----------------------------------------------')
                print('Hello. Receive test. Msg is "{}"'.format(_str))
                print('----------------------------------------------')
                logging.info('----------------------------------------------')
                logging.info('Hello. Receive test. Msg is "{}"'.format(_str))
                logging.info('----------------------------------------------')
        except:
            pass
        if not isHello:
            try:
                params = json.loads(data.decode())
                sos = False
                if 'sos' in params:
                    if params['sos'] == 1:
                        sos = True
                        print('----------------------------------------------')
                        print(' SOS')
                        print(params)
                        print(' SOS')
                        print('----------------------------------------------')
                        logging.info('----------------------------------------------')
                        logging.info(' SOS')
                        logging.info(params)
                        logging.info(' SOS')
                        logging.info('----------------------------------------------')
                else:
                    print(params)
                mgPicoEventMetaData = mgs['mgPicoEventMetaData']
                id = oEventID()
                params['id']                = id
                params['imo']               = int(params['imo'])
                params['mmsi']              = int(params['mmsi'])
                params['u32_UTCtimestamp']  = float(params['timestamp'])
                params['UTCtime']           = datetime.datetime.fromtimestamp(float(params['timestamp'])).strftime("%Y%m%dT%H%M%S.%fZ")
                lat = None
                lon = None
                if 'lat' in params and 'lon' in params:
                    lat = float(params['lat'])
                    lon = float(params['lon'])
                    if lat is not None and lon is not None:
                        params['location'] = { 'type': "Point", 'coordinates': Point((float(lon), float(lat)))['coordinates'] }
                        params['lon'] = lon
                        params['lat'] = lat
                mgPicoFind(seacom_id=params['seacom_id'], name=params['name'], vessel_name = params['vessel_name'])
                mgPicoEventMetaData.insert_one(params)
                print('---------------------insert_one-------------------------')
                logging.info('---------------------insert_one-------------------------')
                # send msg to seacom CloudCamera
                if lat is not None and lon is not None:
                    gnss_topic = params['name']+'/gnss'
                    _params = {}
                    _params['mmsi']             = int(params['mmsi'])
                    _params['imo']              = int(params['imo'])
                    _params['topic']            = gnss_topic
                    _params['vessel_name']      = params['vessel_name']
                    if 'priority' in params:
                        _params['priority'] = 1
                    _params['callsign']         = params['callsign']
                    _params['seacom_id']        = params['seacom_id']
                    _params['acusn']            = params['acusn']
                    if 'sos' in params: _params['sos']          = params['sos']
                    if 'modemsn' in params: _params['modemsn']          = params['modemsn']
                    if 'antennasn' in params: _params['antennasn']        = params['antennasn']
                    _params['error']            = 0
                    _params['internal_date']    = datetime.datetime.utcnow().strftime("%Y%m%dT%H%M%S.%fZ")
                    _params['EW']               = ""
                    _params['NS']               = ""

                    _params['lat']              = params['lat']
                    _params['lon']              = params['lon']
                    _params['mv']               = ""
                    _params['mvEW']             = ""
                    _params['navStatus']        = ""
                    _params['posMode']          = ""
                    _params['cog']              = 0.0
                    _params['spd']              = 0.0
                    spd = None
                    try:
                        spd = float(params['speed_knots'])
                        _params['spd']  = round(spd,2)
                    except:
                        pass
                    _lastlocation = mgGetPicoLastLocation(seacom_id=params['seacom_id'])
                    if _lastlocation is not None:
                        geoCalcalate = GetDistanceAndBeaing([_lastlocation['lat'],_lastlocation['lon']],[params['lat'],params['lon']], _lastlocation['u32_UTCtimestamp'], params['u32_UTCtimestamp'])
                        if geoCalcalate:
                            if len(geoCalcalate) ==3:
                                _params['cog']       = float(geoCalcalate[1])
                                if spd is None: _params['spd']       = round(float(geoCalcalate[2]*0.53996),2)
                                print(geoCalcalate)
                    else:    
                        pass
                    _params['status']           = ""
                    _gnss_date                  = datetime.datetime.fromtimestamp(params['u32_UTCtimestamp'])
                    _params['date']             = _gnss_date.strftime("%Y%m%dT")
                    _params['time']             = _gnss_date.strftime("%H%M%S.%fZ")
                    msg = zlib.compress(json.dumps(_params).encode())
                    sendGNSS(gnss_topic=gnss_topic,msg=msg)
                    print('---------------------sendGNSS-------------------------')
                    print(json.dumps(_params))
                    logging.info('---------------------sendGNSS-------------------------')
                    logging.info('seacom_id: {}'.format(params['seacom_id']))
                    logging.info('name: {}'.format(params['name']))
                    logging.info('vessel_name: {}'.format(params['vessel_name']))
                    logging.info('reg_number: {}'.format(params['reg_number']))

            except Exception as e:
                print('error', data)
                logging.info(data)
                # print(msgBuff.payload)
                if hasattr(e, 'message'):
                    t_msg = str(e.message)
                else:
                    t_msg = str(e)
                print(t_msg)
                logging.info(t_msg)

def tcp_listen(sock):
    # to do
    while True:
        conn, addr = sock.accept()
        try:
            while True:
                data = conn.recv(1024)
                if len(data) == 0:
                    break
                print("recv:", data)
                logging.info('---------------------tcp_listen-------------------------')
                logging.info('from IP {}'.format(addr))
                logging.info('data {}'.format(data))
                conn.sendall(data)
        except Exception:
            pass
        try:
            conn.close()
        except Exception:
            pass

if __name__ == '__main__':
    import threading
    logging.info('Starting')
    print('Starting')
    UDP_IP = TCP_IP = "0.0.0.0"
    UDP_PORT = TCP_PORT =  6001
    sockTCP = socket.socket(socket.AF_INET, socket.SOCK_STREAM)  # TCP
    sockUDP = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)   # UDP

    # server address to connect to
    server_addressTCP = (UDP_IP, TCP_PORT)
    server_addressUDP = (UDP_IP, TCP_PORT)

    # bind socket to adress and port number 
    sockTCP.bind(server_addressTCP)
    sockUDP.bind(server_addressUDP)

    sockTCP.listen(20)

    t1 = threading.Thread(target=tcp_listen, args=(sockTCP,))
    t2 = threading.Thread(target=udp_listen, args=(sockUDP,))

    print("Waiting for connections...")

    t1.start()
    t2.start()

    t1.join()
    t2.join()
