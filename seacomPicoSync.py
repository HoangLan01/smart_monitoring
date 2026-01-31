__author__ = 'osb holding jsc'

from paho.mqtt import client as mqtt_client
import json
import time
import datetime

import os, logging
basedir = None
try:
    basedir = os.path.abspath(os.path.dirname(__file__))
except:
    basedir = os.getcwd()
logfilename = os.path.join(basedir, '/var/log/seacom/seacomPicoSync.log')

logger = logging.getLogger()
logger.setLevel(logging.DEBUG)
fh = logging.FileHandler(logfilename)
formatter = logging.Formatter("%(asctime)s %(levelname)s %(message)s", "%Y-%m-%d %H:%M:%S")
fh.setFormatter(formatter)
logger.addHandler(fh)


from libs.sos import sosConfig, getSOS, setSOS
broker =  sosConfig['MQTT_BROKER_URL']
port = sosConfig['MQTT_BROKER_PORT']
username  = sosConfig['MQTT_USERNAME']  # Set this item when you need to verify username and password
password = sosConfig['MQTT_PASSWORD']  # Set this item when you need to verify username and password
topic = sosConfig['topic']

import uuid
client_id = str(uuid.uuid4())

def on_connect(client, userdata, flags, rc):
    if rc == 0:
        print("Connected to MQTT Broker!")
        logging.info("Connected to MQTT Broker!")
        subscribe(client)
    else:
        print("Failed to connect, return code %d\n", rc)
        logging.info("Failed to connect, return code %d\n", rc)
def on_disconnect(client, userdata, rc):
    if rc != 0:
        print("Unexpected MQTT disconnection. Will auto-reconnect")
        logging.info("Unexpected MQTT disconnection. Will auto-reconnect")

def on_subscribe(self, mqttc, obj, mid, granted_qos):
    print("Subscribed: " + str(mid) + " " + str(granted_qos))
    logging.info("Subscribed: " + str(mid) + " " + str(granted_qos))

def connect_mqtt() -> mqtt_client:
    client = mqtt_client.Client(client_id)
    client.username_pw_set(username, password)
    client.on_connect = on_connect
    client.connect(broker, port)
    return client

def on_message(client, userdata, msg):
    message = msg
    data = dict(
       topic=message.topic,
       payload=message.payload.decode()
    )
    print('Received message on topic: {topic} with payload: {payload}'.format(**data))
    logging.info('Received message on topic: {topic} with payload: {payload}'.format(**data))
    params = {}
    try:
        params = json.loads(message.payload.decode())
    except Exception as e:
        print(params)
        if hasattr(e, 'message'):
            t_msg = str(e.message)
        else:
            t_msg = str(e)
        print(t_msg)
        logging.info(t_msg)
    if 'mmsi' in params and 'sos' in params:
        setSOS(params['mmsi'],bool(params['sos']))
        logging.info('SOS {}{}'.format(params['mmsi'],bool(params['sos']))) 
    pass

def subscribe(client: mqtt_client):
    client.subscribe(topic)
    client.on_message = on_message
    client.on_disconnect = on_disconnect


def run():
    logging.info('Starting')
    while True:
        client = None
        client = connect_mqtt()
        subscribe(client)
        client.loop_forever()
        
if __name__ == '__main__':
    run()
