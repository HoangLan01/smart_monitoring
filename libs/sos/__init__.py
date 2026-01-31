__author__ = 'osb holding jsc'
import pymongo, random, json
from datetime import datetime
from pymongo import ReturnDocument
from paho.mqtt import client as mqtt_client

SOSs = {}
sosConfig = {
    'MQTT_BROKER_URL': '113.161.141.78',
    # 'MQTT_BROKER_URL': '127.0.0.1',
    'MQTT_BROKER_PORT': 41883,
    'MQTT_USERNAME': 'admin',
    'MQTT_PASSWORD': 'qaz!@#WSX',
    'MQTT_KEEPALIVE': 5,
    'MQTT_TLS_ENABLED': False,
    'topic': 'seacom/soss'
}
from libs.cloudCameras import mgdb
def oSOSEventGetMg(id = 0):
    resp = {}
    id = int(id)
    try:
        collist = mgdb.list_collection_names()
        _collection = 'SOSUpdate'
        mgEventMetaData = mgdb[_collection]
        if _collection not in collist:
            # mgEventMetaData.create_index([("src", pymongo.TEXT)])
            mgEventMetaData.create_index('mmsi', unique = False)
            mgEventMetaData.create_index('sos', unique = False)
        resp['mgSOSUpdate']= mgEventMetaData
    except ValueError as err:
        print(err.args)
    return resp

def mgSOS():
    resp = oSOSEventGetMg()
    return resp

def getSOS(mmsi=''):
    SOSs = {}
    mmsi = str(mmsi)
    _SOSs = mgGetSOSUpdate(mmsi)
    if _SOSs is not None:
        SOSs = _SOSs
    print(SOSs)
    if mmsi in SOSs:
        return {mmsi:SOSs[mmsi]}
    elif mmsi!='':
        return {mmsi:False}
    else:
        return SOSs
    
def setSOS(mmsi='', sos = False):
    mgs = mgSOS()
    mmsi = str(mmsi)
    sos = bool(sos)
    mgSOSUpdate = mgs['mgSOSUpdate']
    query = { "mmsi": mmsi}
    req = mgSOSUpdate.find_one_and_update(query, { '$set': { "sos" : sos} }, return_document = ReturnDocument.AFTER)
    if req is None:
        oneEvent = {}
        oneEvent['mmsi'] = mmsi
        oneEvent['sos'] = sos
        mgSOSUpdate.insert_one(oneEvent)
        return True
    else:
        return True

def mgGetSOSUpdate(mmsi=''):
    mgs = mgSOS()
    resp = {}
    mgSOSUpdate = mgs['mgSOSUpdate']
    query = {}
    if mmsi !='':
        query["mmsi"] = mmsi
    print(query)
    events = mgSOSUpdate.find(query).sort([("mmsi", pymongo.ASCENDING)]).limit(1024)
    print(events)
    for event in events:
        resp[event['mmsi']] = event['sos']
    return resp

broker = sosConfig['MQTT_BROKER_URL']
port = sosConfig['MQTT_BROKER_PORT']
topic = sosConfig['topic']
client_id = f'subscribe-{random.randint(0, 100)}'
username = sosConfig['MQTT_USERNAME']
password = sosConfig['MQTT_PASSWORD']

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

def oneSOStoMQTT(mmsi = '', sos = False):
    if mmsi =='':
        return False
    try:
        client = connect_mqtt()
        client.publish(topic, json.dumps({"mmsi":str(mmsi),"sos":bool(sos)}))
        client.disconnect()
    except Exception as e:
        if hasattr(e, 'message'):
            t_msg = e.message
        else:
            t_msg = str(e)    
        print(t_msg)
    return True



