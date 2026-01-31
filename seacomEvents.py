__author__ = 'osb holding jsc'

import random
import sys
from paho.mqtt import client as mqtt_client
import cv2
import zlib
import json
import base64
from io import BytesIO, StringIO
import numpy as np
from PIL import Image
import time
import datetime
from geojson import Point
from werkzeug.datastructures import FileStorage
from libs.cloudCameras import MIME_types, oEventID, oEventGetMg, oLastedEventUpdate
from libs.functions import name_to_unique, DateFormatIso8601
from libs.cloudCameras.mgFiles import mgFileSave, mgCompanyFind

# ON OFF SOS

from app import app, db
app.app_context().push()
from app.models import scSOS, scShip, scPoint

def onePoint(params):
    if 'lon' not in params or 'lat' not in params or 'mmsi' not in params:
        return False
    scPoint().onePoint(mmsi=params['mmsi'], lat=params['lat'], lon=params['lon'])

def sosonoff(params):
    if 'priority' not in params or 'sos' not in params or 'mmsi' not in params:
        return False
    print('sosonoff 1 ------------ {}'.format(params['mmsi']))
    mmsi = str(params['mmsi'])
    ship = scShip.query.filter_by(mmsi = mmsi).first()
    if not ship:
        return False
    ship_id = ship.id
    isON  = bool(params['sos'])
    isSOS = False
    for sos in ship.sc_soss:
        if sos.enable:
            isSOS = True
    if ship:
        caption = ship.ship_name + ' SOS ON_OFF'
    if isON and not isSOS:
        print('sosonoff 2 ------------ {}'.format(params['mmsi']))
        _point_id = 0
        try:
            _point = scPoint()
            _point.longitude = float(params['lon'])
            _point.latitude = float(params['lat'])
            from time import time
            from datetime import datetime
            from time import strftime, localtime
            from decimal import Decimal
            ts = time()
            event_time = datetime.utcnow().timestamp()
            utc_offset = (datetime.fromtimestamp(ts) - datetime.utcfromtimestamp(ts)).total_seconds()
            date = datetime.fromtimestamp(Decimal(event_time)+Decimal(utc_offset))
            yyyymmdd = date.strftime("%Y%m%d")
            hhmmss = date.strftime("'%H%M%S")
            _point.yyyymmdd = yyyymmdd
            _point.hhmmss = hhmmss
            db.session.add(_point)
            db.session.commit()
            _point_id = _point.id
        except:
            print('sosonoff 2.1 ------------ {}'.format(params['mmsi']))
            db.session.rollback()
        xSOS = scSOS()
        xSOS.caption = caption
        xSOS.sc_ship_id = int(ship_id)
        # xSOS.sc_member_id = int(id)
        if _point_id> 0:
            xSOS.sc_point_id = _point_id
        xSOS.enable = True
        try:
            db.session.add(xSOS)
            db.session.commit()
            xSOS.UpdateNotify()
            db.session.close()
            
            return True
        except:
            print('sosonoff 2.2 ------------ {}'.format(params['mmsi']))
            db.session.rollback()
            return False
        finally:
            db.session.close()
            return False
    if not isON and isSOS:
        print('sosonoff 3 ------------ {}'.format(params['mmsi']))
        from sqlalchemy import or_, and_
        # items = db.session.query(scSOS).filter(and_(scSOS.sc_ship_id == int(ship_id), scSOS.enable==True)).all()
        items = db.session.query(scSOS).filter(and_(scSOS.sc_ship_id == int(ship_id), scSOS.enable==True)).limit(100).all()
        for item in items:
            item.enable = False
            try:
                db.session.commit()
                item.UpdateNotify()
            except:
                db.session.rollback()
        print('sos: 0')
        db.session.close()
        return True
    pass


broker = '127.0.0.1'
port = 1883
topic = "vietthuan/camera"
# client_id = f'subscribe-{random.randint(0, 100)}'
import uuid
client_id = str(uuid.uuid4())
username = 'admin'
password = 'qaz!@#WSX'

mgs = oEventGetMg()

def on_connect(client, userdata, flags, rc):
    if rc == 0:
        print("Connected to MQTT Broker!")
        subscribe(client)
    else:
        print("Failed to connect, return code %d\n", rc)
def on_disconnect(client, userdata, rc):
    if rc != 0:
        print("Unexpected MQTT disconnection. Will auto-reconnect")

def on_subscribe(self, mqttc, obj, mid, granted_qos):
    print("Subscribed: " + str(mid) + " " + str(granted_qos))

def connect_mqtt() -> mqtt_client:
    client = mqtt_client.Client(client_id)
    client.username_pw_set(username, password)
    client.on_connect = on_connect
    client.connect(broker, port)
    return client

def on_message(client, userdata, msg):
    msgBuff = msg
    #print(f"Received `{msg.payload.decode()}` from `{msg.topic}` topic")
    print('size:',sys.getsizeof(msgBuff.payload))
    params = {}
    try:
        params = json.loads(zlib.decompress(msgBuff.payload).decode())
        if 'topic' in params:
            _papams = str(params['topic']).split('/') 
            if len(_papams) ==2:
                if _papams[1] in ('gnss','camera'):
                    id = oEventID()
                    params['id'] = id
                    params['company'] = _papams[0]
                    params['type'] = _papams[1]
                    params['received_time'] = datetime.datetime.utcnow().strftime("%Y%m%dT%H%M%S.%fZ")
                    # dict_keys(['mgEventMetaData', 'mgFileData', 'mgFileFiles', 'mgFileStorage'])
                    mgEventMetaData = mgs['mgEventMetaData']
                    if params['type'] =='gnss':
                        if params['error'] == 0:
                            try:
                                gnss_date = DateFormatIso8601().strptime(params['date']+params['time']).timestamp()
                                params['gnss_date'] = gnss_date
                                lon = params['lon']
                                lat = params['lat']
                                params['location'] = { 'type': "Point", 'coordinates': Point((float(lon), float(lat)))['coordinates'] }
                                if 'priority' in params and 'sos' in params and 'mmsi' in params:
                                    sosonoff(params=params)
                                onePoint(params=params)
                            except:
                                pass
                            params['yyyymmdd'] = params['date'][0:8]
                            print('gnss', params)
                            mgEventMetaData.insert_one(params)
                            oLastedEventUpdate(params)
                            mgCompanyFind(name=params['company'], mmsi=params['mmsi'], gnss=True)
                        else:
                            print('GNSS error')
                    if params['type'] =='camera':
                        try:
                            gnss_date = DateFormatIso8601().strptime(params['date']).timestamp()
                            params['gnss_date'] = gnss_date
                        except:
                            pass    
                        params['yyyymmdd'] = params['date'][0:8]
                        params['name'] = name_to_unique(params['name'])
                        params['npimg'] = base64.b64decode(params['imgArr'].encode())
                        npimg = np.frombuffer(params['npimg'], dtype='uint8')
                        cv2image = cv2.imdecode(npimg, -1)
                        del params['npimg']
                        del params['imgArr']
                        mgEventMetaData.insert_one(params)
                        oLastedEventUpdate(params)
                        mgCompanyFind(name=params['company'], mmsi=params['mmsi'], cameraname=params['name'])
                        # cv2.imshow('imo: '+str(params['imo']) + ' - camera name: ' + params['name'], cv2image)
                        is_success, im_buf_arr = cv2.imencode(".png", cv2image)
                        byte_im = im_buf_arr.tobytes()
                        image = BytesIO(byte_im)
                        content_type  = MIME_types.from_name('png')
                        file = FileStorage(stream = image, content_type = content_type)
                        # # image.close()
                        filename = name_to_unique(params['name'])+'_'+str(params['imo'])+'_'+params['date']+'.png'
                        file.filename = filename
                        try:
                            mgFileSave(id=id, file=file)
                            # file.save(filename)
                        except:
                            pass
        print(params)

            # or using BytesIO
            # io_buf = io.BytesIO(im_buf_arr)
            # key = cv2.waitKey(1) % 256
            # if key == ord('q'):
            #     cv2.destroyAllWindows()
            #     pass
    except Exception as e:
        print(params)
        # print(msgBuff.payload)
        if hasattr(e, 'message'):
            t_msg = str(e.message)
        else:
            t_msg = str(e)
        print(t_msg)
    # key = cv2.waitKey(1) % 256
    # if key == ord('q'):
    #     print('------------------------------------')

def subscribe(client: mqtt_client):
    client.subscribe('#')
    client.on_message = on_message
    client.on_disconnect = on_disconnect


def run():
    while True:
        client = None
        client = connect_mqtt()
        subscribe(client)
        client.loop_forever()

        # try:
        #     client = connect_mqtt()
        #     subscribe(client)
        #     client.loop_forever()
        # except Exception as e:
        #     if hasattr(e, 'message'):
        #         t_msg = str(e.message)
        #     else:
        #         t_msg = str(e)
        #     print(t_msg)
        #     try:
        #         client.disconnect()
        #         client.loop.stop() 
        #     except Exception as e:
        #         if hasattr(e, 'message'):
        #             t_msg = str(e.message)
        #         else:
        #             t_msg = str(e)
        #         print(t_msg)
        #     time.sleep(5)

if __name__ == '__main__':
    run()
