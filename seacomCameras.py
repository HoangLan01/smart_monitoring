import os
from sys import platform
import cv2
import imutils
import numpy as np
import base64
import subprocess as sp
import multiprocessing as mp
import threading

os.environ["OPENCV_FFMPEG_CAPTURE_OPTIONS"] = "rtsp_transport;udp"
import time
# from imutils.video import WebcamVideoStream
from imutils.video import VideoStream
i_start_time = time.time()
def i_process_time(task = 'process_time', reset = True):
    global i_start_time
    print(task, "--- %s seconds ---" % (time.time() - i_start_time))
    if reset:
        i_start_time = time.time()
    pass

videoSources  = []
# videoSources.append(0)
# sc = 'rtsp://admin:Admin*123@192.168.2.4/h_264'
videoSources.append('rtsp://admin:Admin*123@192.168.2.4/h_264')
# videoSources.append('rtsp://admin:Admin123@@192.168.2.5/h_264')

def process_video(src):
    print(src)
    frame_count = 0
    frames_skip = 1
    cap = VideoStream(src=src)
    cv2.namedWindow('frame - '+str(src), cv2.WINDOW_NORMAL)
    while(True):
        i_process_time('----------------------------------------------------------------------------- total', src)
        sub_frame = cap.read()
        if sub_frame is not None:
            sub_frame = imutils.resize(sub_frame, width=640)
            if frame_count % frames_skip == 0:
                i_process_time('processing') 
            frame_count += 1
            cv2.imshow('frame - '+str(src), sub_frame)
            key = cv2.waitKey(1) % 256
            if key == ord('q'):
                break
        else:
            print('xxx',src)
    cap.stop()
    return


if __name__ == "__main__":
    workers = []
    for i in range(len(videoSources)):
        worker = threading.Thread(target=process_video, args=(videoSources[i],))
        worker.setDaemon(True)
        worker.start()
        workers.append(worker)    
    if len(workers)>0:
        print('waiting for finish all jobs')
        for worker in workers:
            worker.join()
        workers = []
        print('end of finish all jobs')
    # cv2.destroyAllWindows()
