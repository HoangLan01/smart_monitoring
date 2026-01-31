__author__ = 'osb holding jsc'

import json

import socket
import logging
from paho.mqtt import client as mqtt_client
import uuid
import datetime
import zlib

import os
from libs.cloudCameras import MIME_types, oEventID
from libs.cloudCameras.mgFiles import mgFileSave, mgCompanyFind
from libs.kingsat.UDPmsgs import oneRecord
from libs.kingsat import oKingsatEventGetMg, mgKingsatFind, mgGetKingsatMapping, mgGetKingsatLastLocation
from libs.functions import GetDistanceAndBeaing
_basedir = None
try:
    basedir = os.path.abspath(os.path.dirname(__file__))
except:
    basedir = os.getcwd()
logfilename = os.path.join(basedir, '/var/log/seacom/seacomKingsatEvents.log')

logger = logging.getLogger()
logger.setLevel(logging.DEBUG)
fh = logging.FileHandler(logfilename)
formatter = logging.Formatter("%(asctime)s %(levelname)s %(message)s", "%Y-%m-%d %H:%M:%S")
fh.setFormatter(formatter)
logger.addHandler(fh)

mgs = oKingsatEventGetMg()
#broker = '113.161.141.78'
#port = 41883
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

def run():
    logging.info('Starting')
    print('Starting')
    UDP_IP = "0.0.0.0"
    UDP_PORT = 6000
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.bind((UDP_IP, UDP_PORT))
    while True:
        data, addr = sock.recvfrom(4096)
        try:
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
                    logging.info('Hello. Receive test. Msg is {}'.format(_str))
                    logging.info('----------------------------------------------')

            except:
                pass
            if not isHello:
                mgKingsatEventMetaData = mgs['mgKingsatEventMetaData']
                params = oneRecord(data)
                id = oEventID()
                params['id'] = id
                params['u32_DrvID'] = params['decode']['u32_DrvID']
                params['s32_modemsn'] = params['decode']['s32_modemsn']
                params['u32_UTCtimestamp'] = params['decode']['u32_UTCtimestamp']
                params['location'] = params['decode']['location']
                if 'lat' in params['decode']:
                    params['lat'] = params['decode']['lat']
                if 'lon' in params['decode']:
                    params['lon'] = params['decode']['lon']
                mgKingsatFind(u32_DrvID=params['decode']['u32_DrvID'],s32_modemsn=params['decode']['s32_modemsn'])
                mgKingsatEventMetaData.insert_one(params)
                # send msg to seacom CloudCamera
                {
                    "id":1,
                    "u32_DrvID":"64E5C35D",
                    "name": "vietthuan",
                    "vessel_name": "ORIENTAL GLORY",
                    "imo":"9104469",
                    "mmsi":"574128000",
                    "callsign":"XVHB",
                    "acusn":"A0423080006",
                    "modemsn":"210750",
                    "antennasn":"P82308002"
                }
                
                item = mgGetKingsatMapping(u32_DrvID=params['decode']['u32_DrvID'])
                # print(json.dumps(params, sort_keys=True, indent=4))
                # logging.info(json.dumps(params, sort_keys=True, indent=4))
                if item is not None:
                    logging.info(params['decode']['u32_DrvID'])
                    _logging = {}
                    _logging['mmsi']             = int(item['mmsi'])
                    _logging['imo']              = int(item['imo'])
                    _logging['topic']            = item['name']+'/gnss'
                    _logging['vessel_name']      = item['vessel_name']
                    _logging['callsign']         = item['callsign']
                    _logging['u32_DrvID']        = params['decode']['u32_DrvID']
                    _logging['acusn']            = item['acusn']
                    _logging['modemsn']          = item['modemsn']
                    _logging['antennasn']        = item['antennasn']

                    logging.info(json.dumps(_logging, sort_keys=True, indent=4))
                else:
                    logging.info(params['decode']['u32_DrvID'])
                    print('Do not has systemdata yet',params['decode']['u32_DrvID'],item)
                print(params['decode']['u32_DrvID'],item)
                if item is not None:
                    atts = ['EW', 'NS', 'cog', 'date', 'lat', 'lon', 'mv', 'mvEW', 'navStatus', 'posMode', 'spd', 'status', 'time']
                    gnss_topic = item['name']+'/gnss'
                    _params = {}
                    _params['mmsi']             = int(item['mmsi'])
                    _params['imo']              = int(item['imo'])
                    _params['topic']            = gnss_topic
                    _params['vessel_name']      = item['vessel_name']
                    _params['callsign']         = item['callsign']
                    _params['u32_DrvID']        = params['decode']['u32_DrvID']
                    _params['acusn']            = item['acusn']
                    _params['modemsn']          = item['modemsn']
                    _params['antennasn']        = item['antennasn']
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

                    _lastlocation = mgGetKingsatLastLocation(u32_DrvID=params['decode']['u32_DrvID'])
                    if _lastlocation is not None:
                        geoCalcalate = GetDistanceAndBeaing([_lastlocation['lat'],_lastlocation['lon']],[params['lat'],params['lon']], _lastlocation['u32_UTCtimestamp'], params['u32_UTCtimestamp'])
                        if geoCalcalate:
                            if len(geoCalcalate) ==3:
                                _params['cog']       = float(geoCalcalate[1])
                                _params['spd']       = round(float(geoCalcalate[2]*0.53996),2)
                                print(geoCalcalate)
                    else:    
                        pass
                    _params['status']           = ""
                    _gnss_date                  = datetime.datetime.fromtimestamp(params['u32_UTCtimestamp'])
                    _params['date']             = _gnss_date.strftime("%Y%m%dT")
                    _params['time']             = _gnss_date.strftime("%H%M%S.%fZ")
                    #print('--------------',_params)
                    msg = zlib.compress(json.dumps(_params).encode())
                    sendGNSS(gnss_topic=gnss_topic,msg=msg)
                    print(params['decode']['u32_DrvID'],'to Events')
        except Exception as e:
            # print(msgBuff.payload)
            if hasattr(e, 'message'):
                t_msg = str(e.message)
            else:
                t_msg = str(e)
            print('error', t_msg)

if __name__ == '__main__':
    run()
