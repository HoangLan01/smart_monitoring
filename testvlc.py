import os
from sys import platform
if platform == "linux" or platform == "linux2":
    pass
elif platform == "darwin":
    pass
elif platform == "win32":
    pass
    os.add_dll_directory(r'C:\Program Files\VideoLAN\VLC')
import vlc
import ctypes
import time
import sys


from PIL import Image
import pathlib

BASE_DIR = pathlib.Path('.').parent.resolve()
path = str(os.path.join(BASE_DIR, 'temp'))
if not os.path.exists(path):
    pathlib.Path(path).mkdir(parents=True, exist_ok=True)

# pl = vlc.MediaPlayer('demo.mp4')
# pl = vlc.MediaPlayer('rtsp://127.0.0.1:8554/')
sc = 'dshow://'
# sc = 'rtsp://admin:VPKWNA@192.168.37.27:554/h264_stream'
# sc = 'rtsp://admin:SMOIYU@192.168.11.243:554/H.264'
# sc = 'rtsp://admin:CIUZQC@192.168.11.48:554/H.264'
# sc = 'rtsp://admin:Admin*123@192.168.2.4/h_264'
# sc = 'rtsp://admin:Admin123@@192.168.2.5/h_264'

pl = vlc.MediaPlayer(sc)


# ratio 16:9:
# 4320p (8K): 7680x4320
# 2160p (4K): 3840x2160
# 1440p (2K): 2560x1440
# 1080p (HD): 1920x1080
# 720p (HD): 1280x720
# 480p (SD): 854x480
# 360p (SD): 640x360
# 240p (SD): 426x240

VIDEOWIDTH = 426
VIDEOHEIGHT = 240

# size in bytes when RV32
size = VIDEOWIDTH * VIDEOHEIGHT * 4
# allocate buffer
buf = (ctypes.c_ubyte * size)()
# get pointer to buffer
buf_p = ctypes.cast(buf, ctypes.c_void_p)

# global frame (or actually displayed frame) counter
# global framenr
framenr = 0

# vlc.CallbackDecorators.VideoLockCb is incorrect
CorrectVideoLockCb = ctypes.CFUNCTYPE(ctypes.c_void_p, ctypes.c_void_p, ctypes.POINTER(ctypes.c_void_p))

import cv2

@CorrectVideoLockCb
def _lockcb(opaque, planes):
    print("lock", file=sys.stderr)
    planes[0] = buf_p


@vlc.CallbackDecorators.VideoDisplayCb
def _display(opaque, picture):
    global framenr
    print("display {}".format(framenr))
    if framenr % 24 == 0:
        # shouldn't do this here! copy buffer fast and process in our own thread, or maybe cycle
        # through a couple of buffers, passing one of them in _lockcb while we read from the other(s).
        img = Image.frombuffer("RGBA", (VIDEOWIDTH, VIDEOHEIGHT), buf, "raw", "BGRA", 0, 1)
        imgfile = os.path.join(BASE_DIR, 'temp', 'img{}.png'.format(framenr))
        img.save(imgfile.format(framenr))
        cv2.imshow('face_aligned', img)
        # key = cv2.waitKey(1) % 256
        # if key == ord('q'):
        #     os._exit()

    framenr += 1
    print (framenr)


vlc.libvlc_video_set_callbacks(pl, _lockcb, None, _display, None)
pl.video_set_format("RV32", VIDEOWIDTH, VIDEOHEIGHT, VIDEOWIDTH * 4)
pl.audio_set_volume(0)

pl.play()
time.sleep(100)