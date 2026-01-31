__author__ = 'osb holding jsc'

from serial import Serial 
from pynmeagps import NMEAReader
import time
import logging
import zlib
import json
import sys
from paho.mqtt import client as mqtt_client
import datetime
import uuid
# adding by LamVT
# on 29th May 2024
gps_fixed = False
NEO_6M = True
pi = None
if NEO_6M:
    import pigpio
    pi = pigpio.pi()
    pi.set_mode(5, pigpio.INPUT)
    try:
        pi.bb_serial_read_close(5)
    except:
        pass
        print('error on bb_serial_read_close')
    try:
        pi.bb_serial_read_open(5, 9600)
    except:
        pass
        print('error on bb_serial_read_open')
print('start')

from libs.ioDevices.ioUtilities import ioDevice

# device = ioDevice()
device = ioDevice(dirs='resends')

def getConfig():
    config = {}

    mqtt = device.getMQTT(type='gnss')
    config['mmsi']      = mqtt['mmsi']
    config['imo']       = mqtt['imo']

    # MQTT parameters
    config['broker']    = mqtt['broker']
    config['port']      = mqtt['port']
    config['topic']     = mqtt['topic']
    config['username']     = mqtt['username']
    config['password']     = mqtt['password']
    gnss = device.getGNSS()
    config['gnssport']     = gnss['gnssport']
    config['waiting']     = gnss['waiting']
    resend  = device.getResend()
    config['resend_waiting']     = resend['waiting']
    config['resend_lifespan']     = resend['lifespan']

    return config

config = getConfig()

client_id = str(uuid.uuid4())
broker = config['broker'] 
port = config['port'] 
topic = config['topic'] 
gnssport = config['gnssport'] 
username = config['username']
password = config['password']
del config['username']
del config['password']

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

def connect_mqtt():
    client = mqtt_client.Client(client_id)
    client.username_pw_set(username, password)
    client.on_publish = on_publish   
    client.on_connect = on_connect
    client.on_disconnect = on_disconnect
    client.connect(broker, port)
    return client

def publish(client, msg):
    result = client.publish(topic+'/'+str(uuid.uuid4()), msg)
    status = result[0]
    if status == 0:
        logging.info('send')
        print('send')
    else:
        logging.info(f"Failed to send message to topic {topic}")
        print(f"Failed to send message to topic {topic}")
        seq = device.getSequence(new=True)
        device.save(body=msg,seq=seq, format='gps')

def on_publish(client,userdata,result):             #create function for callback

    print("data published \n")
    pass

params = {}
stream = None
def run():
    global config
    configBuff = config
    while True:
        client = None
        try:
            client = connect_mqtt()
            client.loop_start()
            i_start_time = time.time()
            first_time = True
            while True:
                # code hera
                while True:
                    logging.info('starting')
                    try:
                        if stream is not None and pi is None:
                            stream.close()  
                    except:
                        pass
                    try:
                        if pi is None:
                            stream = Serial(gnssport, baudrate = 115200, timeout=3)
                            nmr = NMEAReader(stream)
                            # Bản tin GPS và GNSS theo tiêu chuẩn NMEA 4.10
                            # GBS systemId, signalId
                            # GNS navStatus
                            # GRS systemId, signalId
                            # -> GSA systemId
                            # -> GSV signalId
                            # RMC navStatus
                            i_start_time = time.time()
                            for (raw_data, parsed_data) in nmr: 
                                try:
                                    if time.time() - i_start_time > config['waiting'] or first_time:
                                        if parsed_data.msgID == 'RMC':
                                            first_time = False
                                            i_start_time = time.time()
                                            params = {}
                                            params = configBuff
                                            params['error'] = 0
                                            params['internal_date'] = datetime.datetime.utcnow().strftime("%Y%m%dT%H%M%S.%fZ")
                                            atts = ['EW', 'NS', 'cog', 'date', 'lat', 'lon', 'mv', 'mvEW', 'navStatus', 'posMode', 'spd', 'status', 'time']
                                            for att in atts:
                                                if isinstance(parsed_data.__dict__[att], datetime.date): 
                                                    params[att] = parsed_data.__dict__[att].strftime("%Y%m%dT")
                                                elif isinstance(parsed_data.__dict__[att], datetime.time): 
                                                    params[att] = parsed_data.__dict__[att].strftime("%H%M%S.%fZ")
                                                else:
                                                    params[att] = parsed_data.__dict__[att]
                                                # logging.info(att,': ',parsed_data.__dict__[att])
                                                # print(att,': ',parsed_data.__dict__[att], type(parsed_data.__dict__[att]))
                                            if 'error_msg' in params:
                                                del params['error_msg']
                                            logging.info('-----------------msg----------------')
                                            print('-----------------msg----------------')
                                            logging.info(json.dumps(params))
                                            print(json.dumps(params))
                                            logging.info(sys.getsizeof(json.dumps(params)),'-',sys.getsizeof(zlib.compress(json.dumps(params).encode())))
                                            print(sys.getsizeof(json.dumps(params)),'-',sys.getsizeof(zlib.compress(json.dumps(params).encode())))
                                            msg = zlib.compress(json.dumps(params).encode())
                                            publish(client, msg)
                                            # run(zlib.compress(json.dumps(params).encode()))
                                        else:
                                            time.sleep(0.2)    
                                    else:
                                        time.sleep(0.2)
                                        if time.time() - i_resend_time > config['resend_waiting']:
                                            print('client.is_connected(): ',client.is_connected())
                                            i_resend_time    = time.time()
                                            if flag_connected ==1:
                                                # resend here
                                                resends = device.getDirs(file_allows=['gps'])
                                                if len(resends)>0:
                                                    resend = resends[0]
                                                    if isinstance(resend, dict):
                                                        try:                                                
                                                            seq = resend['seq']
                                                            lifespan = resend['lifespan']
                                                            if lifespan:
                                                                msg = device.read(seq=seq, format='gps')
                                                                device.remove(seq=seq, format='gps')
                                                                publish(client, msg)
                                                                print('resend seq:', seq)
                                                                pass
                                                            else:
                                                                device.remove(seq=seq, format='gps')
                                                                print('remove seq:', seq)
                                                                pass
                                                        except:
                                                            pass
                                except:
                                    print('eror', parsed_data)
                                    pass
                        elif pi is not None:
                            # Adding by LamVT
                            try:
                                (count, val) = pi.bb_serial_read(5)
                                print(count)
                                #print(val)
                                lines = val.decode().split('\n')
                                for line in lines:
                                    print('         :',line)
                                    try:
                                        parsed_data = NMEAReader.parse(line)		
                                        #print(parsed_data, parsed_data.msgID)
                                        if parsed_data is not None and parsed_data.msgID == 'RMC' and gps_fixed:
                                            params = {}
                                            params['error'] = 0
                                            params['internal_date'] = datetime.datetime.utcnow().strftime("%Y%m%dT%H%M%S.%fZ")
                                            #<NMEA(GPRMC, time=04:07:21, status=A, lat=21.0317043333, NS=N, lon=105.769578, EW=E, spd=0.027, cog=, date=2024-05-29, mv=, mvEW=, posMode=D)> RMC
                                            atts = ['EW', 'NS', 'cog', 'date', 'lat', 'lon', 'mv', 'mvEW', 'posMode', 'spd', 'status', 'time']
                                            for att in atts:
                                                if isinstance(parsed_data.__dict__[att], datetime.date): 
                                                    params[att] = parsed_data.__dict__[att].strftime("%Y%m%dT")
                                                elif isinstance(parsed_data.__dict__[att], datetime.time): 
                                                    params[att] = parsed_data.__dict__[att].strftime("%H%M%S.%fZ")
                                                else:
                                                    params[att] = parsed_data.__dict__[att]
                                                # logging.info(att,': ',parsed_data.__dict__[att])
                                                # print(att,': ',parsed_data.__dict__[att], type(parsed_data.__dict__[att]))
                                            if 'error_msg' in params:
                                                del params['error_msg']
                                            print('---------')
                                            print('GPS NEO6M', params)
                                            print('---------')
                                            logging.info('-----------------msg----------------')
                                            print('-----------------msg----------------')
                                            logging.info(json.dumps(params))
                                            print(json.dumps(params))
                                            logging.info(sys.getsizeof(json.dumps(params)),'-',sys.getsizeof(zlib.compress(json.dumps(params).encode())))
                                            print(sys.getsizeof(json.dumps(params)),'-',sys.getsizeof(zlib.compress(json.dumps(params).encode())))
                                            msg = zlib.compress(json.dumps(params).encode())
                                            publish(client, msg)
                                        if parsed_data is not None and parsed_data.msgID == 'GGA':
                        #                    GGA          Global Positioning System Fix Data
                        #                    123519       Fix taken at 12:35:19 UTC
                        #                    4807.038,N   Latitude 48 deg 07.038' N
                        #                    01131.000,E  Longitude 11 deg 31.000' E
                        #                    1            Fix quality: 0 = invalid
                        #                                           1 = GPS fix (SPS)
                        #                                           2 = DGPS fix
                        #                                           3 = PPS fix
                        #                                           4 = Real Time Kinematic
                        #                                           5 = Float RTK
                        #                                           6 = estimated (dead reckoning)
                        #                                           7 = Manual input mode
                        #                                           8 = Simulation mode
                        #                    08           Number of satellites being tracked
                        #                    0.9          Horizontal dilution of position
                        #                    545.4,M      Altitude, Meters, above mean sea level
                        #                    46.9,M       Height of geoid (mean sea level) above WGS84
                        #                                  ellipsoid
                        #                    (empty field) time in seconds since last DGPS update
                        #                    (empty field) DGPS station ID number
                        #                    *47          the checksum data, always begins with *
                                            params = {}
                                            atts = ['time', 'lat', 'NS', 'lon', 'EW', 'quality', 'numSV', 'HDOP', 'alt', 'altUnit', 'sep', 'sepUnit', 'diffAge', 'diffStation']
                                            for att in atts:
                                                if isinstance(parsed_data.__dict__[att], datetime.date): 
                                                    params[att] = parsed_data.__dict__[att].strftime("%Y%m%dT")
                                                elif isinstance(parsed_data.__dict__[att], datetime.time): 
                                                    params[att] = parsed_data.__dict__[att].strftime("%H%M%S.%fZ")
                                                else:
                                                    params[att] = parsed_data.__dict__[att]
                                                # logging.info(att,': ',parsed_data.__dict__[att])
                                                # print(att,': ',parsed_data.__dict__[att], type(parsed_data.__dict__[att]))
                                            if 'error_msg' in params:
                                                del params['error_msg']
                                            if int(params['quality'])==0:
                                                gps_fixed = False
                                                pi.write(2, 0)
                                                print('---------')
                                                print('GPS invalid', params)
                                                print('---------')
                                            else:
                                                gps_fixed = True
                                                pi.write(2, 1)
                                                print('---------')
                                                print('GPS fixed', params)
                                                print('---------')
                                        elif parsed_data is not None:
                                            pass
                                            #print(parsed_data)
                                    except Exception as e:
                                        if hasattr(e, 'message'):
                                            t_msg = str(e.message)
                                        else:
                                            t_msg = str(e)
                                        print('error',t_msg)	
                            except:
                                pass
                                print('error')
                            time.sleep(5)
                            # 
                            pass
                        logging.info('done')
                    except Exception as e:
                        if hasattr(e, 'message'):
                            t_msg = str(e.message)
                        else:
                            t_msg = str(e)
                        if time.time() - i_start_time > config['waiting'] or first_time:
                            params = None
                            params = {}
                            atts = ['EW', 'NS', 'cog', 'date', 'lat', 'lon', 'mv', 'mvEW', 'navStatus', 'posMode', 'spd', 'status', 'time']
                            for att in atts:
                                if att in configBuff:
                                    del configBuff[att]
                            params = configBuff
                            params['error_msg'] = t_msg
                            params['error'] = 1
                            params['internal_date'] = datetime.datetime.utcnow().strftime("%Y%m%dT%H%M%S.%fZ")
                            logging.info(json.dumps(params))
                            print(json.dumps(params))
                            print('config',json.dumps(config))
                            logging.error(str(sys.getsizeof(json.dumps(params)))+'-'+str(sys.getsizeof(zlib.compress(json.dumps(params).encode()))))
                            msg = zlib.compress(json.dumps(params).encode())
                            publish(client, msg)
                            # run(zlib.compress(json.dumps(params).encode()))
                        logging.error(t_msg)
                        print('error',t_msg)
                    time.sleep(5)
                pass
        except Exception as e:
            if hasattr(e, 'message'):
                t_msg = str(e.message)
            else:
                t_msg = str(e)
            print(t_msg)
            try:
                client.disconnect()
                client.loop.stop() 
            except Exception as e:
                if hasattr(e, 'message'):
                    t_msg = str(e.message)
                else:
                    t_msg = str(e)
                print(t_msg)
            time.sleep(5)


if __name__ == '__main__':
    run()

