__author__ = 'osb holding jsc'

from flask import Flask, jsonify
from flask_mqtt import Mqtt
import json
app = Flask(__name__)

from libs.sos import sosConfig, getSOS, setSOS
# app.config['MQTT_BROKER_URL'] = sosConfig['MQTT_BROKER_URL']
# app.config['MQTT_BROKER_PORT'] = sosConfig['MQTT_BROKER_PORT']
# app.config['MQTT_USERNAME'] = sosConfig['MQTT_USERNAME']  # Set this item when you need to verify username and password
# app.config['MQTT_PASSWORD'] = sosConfig['MQTT_PASSWORD']  # Set this item when you need to verify username and password
# app.config['MQTT_KEEPALIVE'] = sosConfig['MQTT_KEEPALIVE']  # Set KeepAlive time in seconds
# app.config['MQTT_TLS_ENABLED'] = sosConfig['MQTT_TLS_ENABLED']  # If your server supports TLS, set it True
# topic = sosConfig['topic']

# mqtt_client = Mqtt(app)

# @mqtt_client.on_disconnect()
# def on_disconnect():
#     global flag_connected
#     flag_connected = 0
#     print("client disconnected ok")
    
# @mqtt_client.on_connect()
# def handle_connect(client, userdata, flags, rc):
#    if rc == 0:
#        print('Connected successfully')
#        mqtt_client.subscribe(topic) # subscribe topic
#    else:
#        print('Bad connection. Code:', rc)

# @mqtt_client.on_message()
# def handle_mqtt_message(client, userdata, message):
#     data = dict(
#        topic=message.topic,
#        payload=message.payload.decode()
#     )
#     print('Received message on topic: {topic} with payload: {payload}'.format(**data))
#     params = {}
#     try:
#         params = json.loads(message.payload.decode())
#     except Exception as e:
#         print(params)
#         if hasattr(e, 'message'):
#             t_msg = str(e.message)
#         else:
#             t_msg = str(e)
#         print(t_msg)
#     if 'mmsi' in params and 'sos' in params:
#         setSOS(params['mmsi'],bool(params['sos']))

@app.route("/")
def hello_world():
    return "<p>Hello, seacom MCU API!</p>"

@app.route('/sos', defaults={'mmsi': 0}, methods=['GET'])
@app.route('/sos/<int:mmsi>', methods=['GET'])
def sos(mmsi):
    if mmsi==0: mmsi=''
    return jsonify(getSOS(str(mmsi)))

if __name__ == '__main__':
   app.run(host='0.0.0.0', port=8000, debug=False)