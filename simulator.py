import os
from sys import platform
if platform == "linux" or platform == "linux2":
    pass
elif platform == "darwin":
    pass
elif platform == "win32":
    pass
    try:
        os.add_dll_directory(r'C:\Program Files\NVIDIA GPU Computing Toolkit\CUDA\v11.8\bin')
    except:
        pass
import dlib
# import face_recognition
import cv2
import imutils
import numpy as np
import base64
os.environ["OPENCV_FFMPEG_CAPTURE_OPTIONS"] = "rtsp_transport;udp"
import time
# from imutils.video import WebcamVideoStream
from imutils.video import VideoStream
from libs.face_recognition.oFaceUtils import oVggFaceUtils
from libs.face_recognition.oFaceUtils import oImageFile
from libs.face_recognition.oFaceUtils import RECOGNIZER
import time
i_start_time = time.time()
def i_process_time(task = 'process_time', reset = True):
    global i_start_time
    print(task, "--- %s seconds ---" % (time.time() - i_start_time))
    if reset:
        i_start_time = time.time()
    pass

import time
from pyModbusTCP.client import ModbusClient
SERVER_HOST = "192.168.11.11"
SERVER_PORT = 502

if __name__ == '__main__':
    frame_count = 0
    frames_skip = 1
    src = 'rtsp://admin:VPKWNA@192.168.37.27:554/h264_stream'
    src = 0
    src = 'rtsp://admin:Admin123@@192.168.2.5/h_264'
    cap = VideoStream(src=src)
    # cap.stream.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    # cap.stream.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
    cap.start()
    while(True):
        i_process_time('----------------------------------------------------------------------------- total')
        # print("--- %s seconds ---" % (time.time() - start_time))
        # start_time = time.time()
        # time.sleep(0.01)
        # Capture frame-by-frame
        sub_frame = cap.read()
        if sub_frame is not None:
            sub_frame = imutils.resize(sub_frame, width=640)
            # print('size---------------', sub_frame.shape)
            # frame = imutils.resize(frame)
            # frame = imutils.resize(frame, width=600)
            if frame_count % frames_skip == 0:
                i_process_time('processing') 
                b64image = base64.b64encode(cv2.imencode('.png', sub_frame)[1]).decode()
                img = oImageFile(b64image=b64image)
                i_process_time('----------------------------------------------------------------------------- oImageFile', reset= False)
                faces_bbs = img.face_locations
                if len(faces_bbs) > 0:
                    # uncomment to get only the biggest face
                    # faces_bbs = [max(faces_bbs, key = lambda x: (x[2]-x[0])*(x[3]-x[1]))]
                    # (top, right, bottom, left)
                    for box in faces_bbs:
                        top, right, bottom, left = box
                        pt1 = (int(left), int(top))
                        pt2 = (int(right), int(bottom))
                        # Draw bounding boxes
                        cv2.rectangle(sub_frame, pt1, pt2, (0, 255 ,0), 1)
                # print('img.id',img.id)
                if img.id!=0:
                    top, right, bottom, left = img.max_face
                    cv2.putText(sub_frame, 'ID: {} - {:.2%}'.format(img.id, img.prop), (left, top), cv2.FONT_HERSHEY_COMPLEX_SMALL, 1, (255, 255, 0), 1)
                    if img.id==2:
                        import random
                        i_process_time('start modbus')
                        c = ModbusClient(host=SERVER_HOST, port=SERVER_PORT, auto_open=True, auto_close=True, debug= False, unit_id=1)
                        c.write_single_coil(16,random.randint(0, 1))
                        i_process_time('stop modbus')

            frame_count += 1
            cv2.imshow('frame', sub_frame)
            if img.face_img is not None:
                cv2.imshow('face_aligned', img.face_img)
            key = cv2.waitKey(1) % 256
            if key == ord('q'):
                break
            else:
                try:
                    id = int(chr(key))
                    if id == 0:
                        oVggFaceUtils().initVggfaceIndex()
                        RECOGNIZER.reload()
                        print('------------------------------------------ initVggfaceIndex')
                    else:
                        if img.sample is not None:
                            oVggFaceUtils().addOneImage(img.sample, id)
                            RECOGNIZER.reload()
                            print('------------------------------------------ addOneImage', id)
                except:
                    pass
                    print ('you press %s' % chr(key))
                

    
    # When everything done, release the capture
    cap.stop()
    cv2.destroyAllWindows()
