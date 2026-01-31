from os import environ, path
from config import Config as appConfig
basedir = path.abspath(path.dirname(__file__))

class Config:
    # ENABLE_QUEUE = True
    ENABLE_QUEUE = True
    RABBITMQ_HOST = appConfig.RABBITMQ['Host']
    RABBITMQ_PORT = appConfig.RABBITMQ['Port']
    RABBITMQ_USERNAME = appConfig.RABBITMQ['Username']
    RABBITMQ_PASSWORD = appConfig.RABBITMQ['Password']
    RABBITMQ_TTL = appConfig.RABBITMQ['TTL']
    CAMERA1_SOURCE = 'rtsp://192.168.88.191:8080/video/h264'
    CAMERA2_SOURCE = 'rtsp://admin:HYTMQD@192.168.88.221'
    CAMERA3_SOURCE = 'rtsp://admin:LNZPFW@192.168.88.161'
    CAMERA4_SOURCE = 'rtsp://admin:GXEKRA@192.168.88.212'
    QUEUE_RECEIVE_CHECK = 'FaceID_Queue' #queue_name
    QUEUE_RECEIVE_CAM = 'faceid_cameras_queue'
    QUEUE_SEND_ADD_USER_INFO = 'faceid_capture_req'
    QUEUE_SEND_ADD_USER_INFO_UPLOAD = 'raw_data_128'
    QUEUE_SEND_CHECK_IN = 'faceid_check_in_req'
    QUEUE_SEND_FACE_128 = 'face_128'
    


