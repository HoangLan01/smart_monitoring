__author__ = 'osb holding jsc'
# sử dụng kiểm tra camere trên tàu đã được gửi về VTU chưa
# pip install numpy
# pip install opencv-python
# pip install paho-mqtt
# pip install Pillow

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
from werkzeug.datastructures import FileStorage


broker = '113.161.141.78'
port = 41883
topic = "vietthuan/camera"
# client_id = f'subscribe-{random.randint(0, 100)}'
import uuid
client_id = str(uuid.uuid4())
username = 'admin'
password = 'qaz!@#WSX'

def on_connect(client, userdata, flags, rc):
    if rc == 0:
        print("Connected to MQTT Broker!")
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
    # print(f"Received `{msg.payload.decode()}` from `{msg.topic}` topic")
    print(sys.getsizeof(msgBuff.payload))
    try:
        params = json.loads(zlib.decompress(msgBuff.payload).decode())
        print(params.keys())
        params['npimg'] = base64.b64decode(params['imgArr'].encode())
        npimg = np.frombuffer(params['npimg'], dtype='uint8')
        cv2image = cv2.imdecode(npimg, -1)
        cv2.imshow('imo: '+str(params['imo']) + ' - camera name: ' + params['name'], cv2image)
        is_success, im_buf_arr = cv2.imencode(".png", cv2image)
        byte_im = im_buf_arr.tobytes()
        image = BytesIO(byte_im)
        from libs.cloudCameras import MIME_types, oEventID
        from libs.functions import name_to_unique
        from libs.cloudCameras.mgFiles import mgFileSave
        content_type  = MIME_types.from_name('png')
        file = FileStorage(stream = image, content_type = content_type)
        # # image.close()
        filename = name_to_unique(params['name'])+'_'+str(params['imo'])+'_'+params['date']+'.png'
        file.filename = filename
        id = oEventID()
        try:
            mgFileSave(id=id, file=file)
            file.save(filename)
        except:
            pass

        # or using BytesIO
        # io_buf = io.BytesIO(im_buf_arr)
        key = cv2.waitKey(1) % 256
        if key == ord('q'):
            cv2.destroyAllWindows()
            pass
    except:
        print(msgBuff.payload)
    # key = cv2.waitKey(1) % 256
    # if key == ord('q'):
    #     print('------------------------------------')

def subscribe(client: mqtt_client):
    client.subscribe(topic+"/+")
    client.on_message = on_message
    client.on_disconnect = on_disconnect


def run():
    while True:
        client = None
        try:
            client = connect_mqtt()
            subscribe(client)
            # client.loop_start()
            # i_start_time = time.time()
            # while True:
            #     #code for publishing
            #     if time.time() - i_start_time > 15:
            #         i_start_time = time.time()
            #         time.sleep(0.001)
            #         print('waiting')
            #     pass
            client.loop_forever()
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
