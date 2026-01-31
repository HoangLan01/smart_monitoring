__author__ = 'osb holding jsc'
# sử dụng kiểm tra GNSS trên tàu đã được gửi về VTU chưa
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
import uuid


broker = '113.161.141.78'
port = 41883
topic = "vietthuan/gnss"
client_id = f'subscribe-{random.randint(0, 100)}'
username = 'vietsea'
password = 'qaz!@#WSX'


def connect_mqtt() -> mqtt_client:
    def on_connect(client, userdata, flags, rc):
        if rc == 0:
            print("Connected to MQTT Broker!")
        else:
            print("Failed to connect, return code %d\n", rc)

    client = mqtt_client.Client(client_id)
    client.username_pw_set(username, password)
    client.on_connect = on_connect
    client.connect(broker, port)
    return client


def subscribe(client: mqtt_client):
    def on_message(client, userdata, msg):
        params = json.loads(zlib.decompress(msg.payload).decode())
        print(f"Received `{json.dumps(params)}` from `{msg.topic}` topic")
        key = cv2.waitKey(1) % 256
        if key == ord('q'):
            print('------------------------------------')
    # client.subscribe(topic)
    client.subscribe(topic+"/+")
    client.on_message = on_message


def run():
    client = connect_mqtt()
    subscribe(client)
    client.loop_start()
    while True:
        #code for publishing
        time.sleep(5)
        print('waiting')
        pass
    # client.loop_forever()


if __name__ == '__main__':
    run()
