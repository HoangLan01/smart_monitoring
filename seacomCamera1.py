__author__ = 'osb holding jsc'
import os
import cv2
import imutils
from imutils.video import VideoStream
import numpy as np
import base64
from paho.mqtt import client as mqtt_client
import logging
import json
import zlib
import sys
import datetime
import time
import uuid

os.environ["OPENCV_FFMPEG_CAPTURE_OPTIONS"] = "rtsp_transport;udp"
# from imutils.video import WebcamVideoStream
i_start_time = time.time()
def i_process_time(task = 'process_time', reset = True):
    global i_start_time
    logging.info(task, "--- %s seconds ---" % (time.time() - i_start_time))
    if reset:
        i_start_time = time.time()
    pass

config = {}
# Camera parameters
config['src']       = 0
# config['src']       = 'rtsp://admin:Admin123@@192.168.2.5/h_264'
config['name']       = 'cam 5'

config['mmsi']      = 574004330
config['imo']       = 9330094

# MQTT parameters
config['broker']    = '113.161.141.78'
config['port']      = 41883
config['topic']     = "vietsea/camera"
config['username']     = "vietsea"
config['password']     = "qaz!@#WSX"

config['width']     = 640
config['waiting']     = 5 #second

# client_id = f'publish-{random.randint(0, 1000)}'

client_id = str(uuid.uuid4())
broker = config['broker'] 
port = config['port'] 
topic = config['topic'] 
src = config['src'] 

username = config['username']
password = config['password']
del config['username']
del config['password']


def on_disconnect(client, userdata, rc):
    print("client disconnected ok")

def on_connect(client, userdata, flags, rc):
    if rc == 0:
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
    # result: [0, 1]
    status = result[0]
    if status == 0:
        # print(f"Send `{msg}` to topic `{topic}`")
        print('send')
    else:
        print(f"Failed to send message to topic {topic}")

def on_publish(client,userdata,result):             #create function for callback
    print("data published \n")
    pass

def run():
    while True:
        client = None
        try:
            client = connect_mqtt()
            client.loop_start()
            i_start_time = time.time()
            while True:
                # code hera
                while True:
                    logging.info('starting')
                    frame_count = 0
                    frames_skip = 10
                    cap = VideoStream(src=src)
                    cap.start()
                    # cv2.namedWindow('frame - '+str(src), cv2.WINDOW_NORMAL)
                    first_time = True
                    i_start_time = time.time()
                    while(True):
                        # i_process_time('----------------------------------------------------------------------------- total', src)
                        if time.time() - i_start_time > config['waiting'] or first_time:
                            first_time      = False
                            i_start_time    = time.time()
                            try:
                                # cap = VideoStream(src=src)
                                # cap.start()
                                sub_frame = cap.read()
                                if sub_frame is not None:
                                    sub_frame = imutils.resize(sub_frame, width=config['width'] )
                                    if frame_count % frames_skip == 0:
                                        i_process_time('processing') 
                                    frame_count += 1
                                    # cv2.imshow('frame', sub_frame)
                                    # cv2.imshow('frame - '+str(src), sub_frame)
                                    params = {}
                                    params = config
                                    b64image = base64.b64encode(cv2.imencode('.png', sub_frame)[1]).decode()
                                    params['imgArr'] = b64image
                                    params['date'] = datetime.datetime.utcnow().strftime("%Y%m%dT%H%M%S.%fZ")
                                    
                                    logging.info(str(sys.getsizeof(json.dumps(params)))+'-'+str(sys.getsizeof(zlib.compress(json.dumps(params).encode()))))
                                    print(str(sys.getsizeof(json.dumps(params)))+'-'+str(sys.getsizeof(zlib.compress(json.dumps(params).encode()))))
                                    # run('x')
                                    msg = zlib.compress(json.dumps(params).encode())
                                    publish(client, msg)
                                    # cv2.imshow('xxx',sub_frame )
                                    # key = cv2.waitKey(1) % 256
                                    logging.info(frame_count)
                                    # if key == ord('q'):
                                    #     break
                                else:
                                    break
                                # time.sleep(0.01)
                                # try:
                                #     cap.stream.stream.release()
                                #     cap.stream.stop()
                                #     cap.stop()
                                # except:
                                #     pass
                                # time.sleep(config['waiting'])
                            except Exception as e:
                                if hasattr(e, 'message'):
                                    t_msg = e.message
                                else:
                                    t_msg = str(e)
                                logging.error(t_msg)
                                break
                        else:
                            time.sleep(0.2)
                    try:
                        cap.stop()
                        cv2.destroyAllWindows()
                    except:
                        pass
                    time.sleep(5)

                #code for publishing
                if time.time() - i_start_time > 15:
                    i_start_time = time.time()
                    time.sleep(0.001)
                    print('waiting')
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
    client = connect_mqtt()
    client.loop_start()
    publish(client, msg)
    # client.loop_stop()
    # client.disconnect()
    # client.loop.stop() 

if __name__ == '__main__':
    run()
    
    