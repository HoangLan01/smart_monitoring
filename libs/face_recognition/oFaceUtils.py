import json
import os
import re
import uuid
import logging

# import imaplib
# import email
# from email.header import decode_header
# import csv
# import xlrd
# import xlwt
# from bs4 import BeautifulSoup
# import xlwt
# import openpyxl as xl
# from lxml import etree


from pathlib import Path
from datetime import datetime
from werkzeug.datastructures import FileStorage
from werkzeug.utils import secure_filename
from io import BytesIO, StringIO
import requests
from enum import Enum

import cv2
import os
import base64
import pathlib
import numpy as np
import nmslib
import pickle
import ast

from sys import platform
if platform == "linux" or platform == "linux2":
    pass
elif platform == "darwin":
    pass
elif platform == "win32":
    cuda_dll = r'C:\Program Files\NVIDIA Corporation\NvStreamSrv'
    try:
        os.add_dll_directory(cuda_dll)
    except:
        print()
        pass

import dlib
try:
    dlib.DLIB_USE_CUDA=True
except:
    pass

from scipy.spatial import distance as dist

import imutils
from imutils import face_utils
from imutils.face_utils import FaceAligner
from imutils import face_utils


from libs.face_recognition import faceconf

import time
start_time = time.time()
def process_time(task = 'task', reset = True, speed = False):
    global start_time
    print(task, "--- %s seconds ---" % (time.time() - start_time))
    if reset:
        start_time = time.time()

def nparray2string(nparray):
    shape = nparray.shape
    array_str = base64.b64encode(nparray.tobytes()).decode()
    dtype = nparray.dtype
    rs = {
        "dtype": str(dtype),
        "shape": str(shape),
        "array_str": array_str
    }
    return json.dumps(rs)

def string2nparray(rs_from_np2str):
    rs = json.loads(rs_from_np2str)
    dtype, shape, array_str = rs['dtype'], ast.literal_eval(rs['shape']), rs['array_str']
    array = base64.b64decode(array_str.encode())
    nparray = np.frombuffer(array, dtype).reshape(shape)
    return nparray

# Detector
from abc import ABC, abstractmethod
class Detector(ABC):
    def __init__(self):
        pass
    @abstractmethod
    def detect(self, img):
        """
        return array of (top, right, bottom, left)
        """
        pass

# from face_recognition import face_locations
# class HogDetector(Detector):
#     def __init__(self, *args, **kwargs):
#         super(HogDetector, self).__init__()

#     def detect(self, img):
#         _face_locations = face_locations(img, model='hog')
#         return _face_locations


# init dlib
detector = dlib.get_frontal_face_detector()
# Shape predictor: https://github.com/italojs/facial-landmarks-recognition/blob/master/shape_predictor_68_face_landmarks.dat
predictor = dlib.shape_predictor(faceconf['shape_predictor_68_face_landmarks.dat'])


# EyeBlink
class dlibEyeBlink():
    def __init__(self, EYE_AR_THRESH = 0.3):
        (self.lStart, self.lEnd) = face_utils.FACIAL_LANDMARKS_IDXS["left_eye"]
        (self.rStart, self.rEnd) = face_utils.FACIAL_LANDMARKS_IDXS["right_eye"]
        self.EYE_AR_THRESH = EYE_AR_THRESH
        pass
    def eye_aspect_ratio(self, eye):
        A = dist.euclidean(eye[1], eye[5])
        B = dist.euclidean(eye[2], eye[4])
        C = dist.euclidean(eye[0], eye[3])
        ear = (A + B) / (2.0 * C)
        return ear
    def blink(self, img = None, face_img = None):
        ear = None
        frame = imutils.resize(img, width=800)
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        rects = detector(gray, 0)
        if len(rects)>0:
            # resp_faces = list(map(lambda x: [x.top(), x.right(), x.bottom(), x.left()], faces))
            rect = max(rects, key=lambda x:((x.bottom()-x.top()) * (x.right()-x.left())))
            shape = predictor(gray, rect)
            shape = face_utils.shape_to_np(shape)
            leftEye = shape[self.lStart:self.lEnd]
            rightEye = shape[self.rStart:self.rEnd]
            leftEAR = self.eye_aspect_ratio(leftEye)
            rightEAR = self.eye_aspect_ratio(rightEye)
            ear = (leftEAR + rightEAR) / 2.0
        return ear
        

# Detector And Aligment
face_size=256
padding=25
desiredFaceWidth = face_size + padding*2
fa = FaceAligner(predictor, desiredFaceWidth=desiredFaceWidth)

class DlibDetectorAndAligment(Detector):
    def __init__(self, *args, **kwargs):
        super(DlibDetectorAndAligment, self).__init__()
        self.face_size = face_size
        self.padding = 25
        self.desiredFaceWidth = self.face_size + self.padding*2

    def detect(self, img):
        # detector = self.detector
        # fa = self.fa
        frame = img
        gray_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        resp_faces = []
        face_aligned = None
        faces = detector(gray_frame, 0)
        if len(faces)>0:
            # [(left, top), (right, bottom)]
            resp_faces = list(map(lambda x: [x.top(), x.right(), x.bottom(), x.left()], faces))
            max_face = max(resp_faces, key=lambda face:((face[2]-face[0]) * (face[1]-face[3])))
            top, right, bottom, left = max_face
            # print(faces, max_face)
            rect = dlib.rectangle(int(left), int(top), int(right), int(bottom))
            face_aligned = fa.align(frame, gray_frame, rect)
            face_aligned = face_aligned[self.padding: self.desiredFaceWidth-self.padding, self.padding: self.desiredFaceWidth-self.padding]
        return resp_faces, face_aligned


# Aligment Faceimages
class FaceStraighten:
    def __init__(self, face_size=256, padding=25):
        predictor = dlib.shape_predictor(faceconf['shape_predictor_68_face_landmarks.dat'])
        self.padding = padding
        self.desiredFaceWidth = face_size + self.padding*2
        self.fa = FaceAligner(predictor, desiredFaceWidth=self.desiredFaceWidth)

    def align(self, image, bb):
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        rect = dlib.rectangle(int(bb[0]), int(bb[1]), int(bb[2]), int(bb[3]))
        face_aligned = self.fa.align(image, gray, rect)
        face_aligned = face_aligned[self.padding: self.desiredFaceWidth-self.padding, self.padding: self.desiredFaceWidth-self.padding]
        return face_aligned

# VGGFace
from keras_vggface.vggface import VGGFace
from keras_vggface.utils import preprocess_input
from keras.preprocessing import image as img_keras
vgg_model = VGGFace(model='resnet50', include_top=False, input_shape=(224, 224, 3), pooling='avg')

class EmbeddingVggface():
    def __init__(self):
        self.vgg_model = vgg_model
        process_time('-- init vgg_model')
    def GetEmbeddingVggface(self, face_img):
        process_time('-- start get GetEmbeddingVggface')
        face_img = cv2.cvtColor(face_img, cv2.COLOR_BGR2RGB)
        face_img = cv2.resize(face_img, (224, 224))
        # face_img = cv2.cvtColor(face_img, cv2.COLOR_BGR2RGB)
        face_img = img_keras.img_to_array(face_img)
        samples = np.expand_dims(face_img, axis=0)
        samples = preprocess_input(samples, version=2)
        # print('samples', samples.shape)
        emb = self.vgg_model.predict(samples)
        process_time('-- end get GetEmbeddingVggface')
        return emb

# VggFace Utilities
class oVggFaceUtils():
    def __init__(self):
        self.index_path  = faceconf['index_path']
        self.embedding_path = faceconf['embedding_path']
        self.index_time_params = {'M': 15, 'indexThreadQty': 4, 'efConstruction': 100, 'post' : 2}
        if not os.path.isfile(self.embedding_path):
            self.initVggfaceIndex()
    
    def initVggfaceIndex(self):
        index_path  = self.index_path
        embedding_path = self.embedding_path
        index_time_params = self.index_time_params
        X = []
        y = []
        X.append(np.full((2048), 0.0))
        y.append(0)
        zipped = list(zip(y, X))
        zipped = sorted(zipped, key=lambda x: x[0])
        y, X = zip(*zipped)
        data = {"encodings": X, "ids": y}
        knownEncodings = np.array(X)
        embeddings = np.array(knownEncodings)
        index = nmslib.init(method='hnsw', space='cosinesimil', data_type=nmslib.DataType.DENSE_VECTOR)
        index.addDataPointBatch(embeddings)
        index.createIndex(index_time_params, print_progress=True)
        index.saveIndex(index_path, save_data=True)
        f = open(embedding_path, "wb")
        f.write(pickle.dumps(data))
        f.close()
        pass
    
    def CreateNmslibIndex(self, embeddings, data = None, save_index = True):
        index_path  = self.index_path
        embedding_path = self.embedding_path
        index_time_params = self.index_time_params
        embeddings = np.array(embeddings)
        index = nmslib.init(method='hnsw', space='cosinesimil', data_type=nmslib.DataType.DENSE_VECTOR)
        index.addDataPointBatch(embeddings)
        index.createIndex(index_time_params, print_progress=True)
        if save_index:
            index.saveIndex(index_path, save_data=True)
            if data is not None:
                f = open(embedding_path, "wb")
                f.write(pickle.dumps(data))
                f.close()
        else:
            return index
        pass

    def addOneImage(self, sample, id):
        index_path  = self.index_path
        embedding_path = self.embedding_path
        index_time_params = self.index_time_params
        if not os.path.isfile(embedding_path):
            self.initVggfaceIndex()
        data_embedded = pickle.loads(open(embedding_path, "rb").read())
        y = list(data_embedded['ids'])
        X = list(data_embedded['encodings'])
        X.append(sample)
        y.append(id)
        zipped = list(zip(y, X))
        zipped = sorted(zipped, key=lambda x: x[0])
        y, X = zip(*zipped)
        data = {"encodings": X, "ids": y}
        knownEncodings = np.array(X)
        self.CreateNmslibIndex(knownEncodings, data=data)

    def TrainNmslibIndex(self, X = [], y = []):
        zipped = list(zip(y, X))
        zipped = sorted(zipped, key=lambda x: x[0])
        y, X = zip(*zipped)
        data = {"encodings": X, "ids": y}
        knownEncodings = np.array(X)
        self.CreateNmslibIndex(embeddings=knownEncodings, data= data, save_index=True)

# Distances Voting by nmslib
embedding_path = faceconf['embedding_path']
index_path = faceconf['index_path']
query_time_params = {'efSearch': 100}
if not os.path.isfile(embedding_path):
    oVggFaceUtils().initVggfaceIndex()
data_embedded = pickle.loads(open(embedding_path, "rb").read())
index = nmslib.init(method='hnsw', space='cosinesimil', data_type=nmslib.DataType.DENSE_VECTOR)
index.loadIndex(index_path, load_data=True)
index.setQueryTimeParams(query_time_params) 

class FaceRecognizer():
    def __init__(self, dist_threshold=0.24, k_nearests=7):
        self.index = index
        self.dist_threshold = dist_threshold
        self.data_labels = data_embedded['ids']
        self.k_nearests = k_nearests
        self.unknown_id = 0

    def reload(self):
        global data_embedded, index
        if not os.path.isfile(embedding_path):
            oVggFaceUtils().initVggfaceIndex()
        data_embedded = pickle.loads(open(embedding_path, "rb").read())
        index = nmslib.init(method='hnsw', space='cosinesimil', data_type=nmslib.DataType.DENSE_VECTOR)
        index.loadIndex(index_path, load_data=True)
        index.setQueryTimeParams(query_time_params) 

        self.index = nmslib.init(method='hnsw', space='cosinesimil', data_type=nmslib.DataType.DENSE_VECTOR)
        self.index.loadIndex(index_path, load_data=True)
        self.index.setQueryTimeParams(query_time_params) 
        self.data_labels = data_embedded['ids']
        self.unknown_id = 0
    
    def get_final_predictions(self, predicted_labels, dists):
        a =  np.zeros(np.max(self.data_labels) + 1) 
        for i,label in enumerate(predicted_labels):
            a[label]+=1.0/(i+dists[i])
        scores=sorted(a[a>0.0])
        ranked_labels=sorted(range(len(a)), key=a.__getitem__)
        candidates =ranked_labels[-len(scores):]
        candidates =candidates[::-1]
        temp_index = np.where(np.array(predicted_labels) == candidates[0])[0]
        predicted_dists = np.array(dists)[temp_index]
        prop = 1- np.mean(predicted_dists)/0.54
        final_id = candidates[0]
        if prop < 0.5:
            final_id = self.unknown_id
        return final_id, prop

    def vote_distances_2(self, distances, f_ids):
        Y_train = self.data_labels
        D = np.array(distances)
        I = np.array(f_ids) 
        predictions = []
        dist_list = []
        for k in range(len(I)):
            la = int(Y_train[I[k]])
            if 1==1:
                dis = D[k]
                dist_list.append(dis)
                if dis > self.dist_threshold:
                    predictions.append(self.unknown_id)
                else:
                    predictions.append(la)
        prediction, prop = self.get_final_predictions(predictions, dist_list)
        return prediction, prop

    def predict(self, embeddings):
        labels = []
        props = []
        if len(embeddings) ==1:
            f_ids, distances = self.index.knnQuery(embeddings, k=self.k_nearests)
            name, prop = self.vote_distances_2(distances, f_ids)
            labels.append(name)
            props.append(prop)
        elif len(embeddings) >1:
            query_results = self.index.knnQueryBatch(embeddings, k = self.k_nearests, num_threads=5)
            labels = []
            props = []
            for i, result in enumerate(query_results):
                distances = result[1]
                f_ids = result[0]
                name, prop = self.vote_distances_2(distances, f_ids)
                labels.append(name)
                props.append(prop)
        # print('labels', labels)
        # print('props', props)
        return labels, props

    def recognize(self, face_img):
        face_img = cv2.cvtColor(face_img, cv2.COLOR_BGR2RGB)
        embedding = EmbeddingVggface().GetEmbeddingVggface(face_img)[0]
        ids, props = self.predict(np.array([embedding]))
        id = ids[0] if ids[0] != self.unknown_id else 0
        return id, props[0]

    def predict_simple(self, embeddings):
        labels, distances = self.index.knnQuery(embeddings, k=self.k_nearests)
        # print('labels', labels)
        # print('distances', distances)
        props = [1- distances[0]]
        if props[0] < 0.5:
            labels = [self.unknown_id]
        return labels, props



# DETECTOR = HogDetector()
# ALIGNER = FaceStraighten(padding=30)
SAMPLE = EmbeddingVggface()
RECOGNIZER = FaceRecognizer()


class MIME_types(Enum):
    epub="application/epub+zip"
    gz="application/gzip"
    jar="application/java-archive"
    json="application/json"
    jsonld="application/ld+json"
    doc="application/msword"
    bin="application/octet-stream"
    ogx="application/ogg"
    pdf="application/pdf"
    rtf="application/rtf"
    azw="application/vnd.amazon.ebook"
    mpkg="application/vnd.apple.installer+xml"
    xul="application/vnd.mozilla.xul+xml"
    xls="application/msexcel"
    eot="application/vnd.ms-fontobject"
    ppt="application/mspowerpoint"
    odp="application/vnd.oasis.opendocument.presentation"
    ods="application/vnd.oasis.opendocument.spreadsheet"
    odt="application/vnd.oasis.opendocument.text"
    pptx="application/vnd.openxmlformats-officedocument.presentationml.presentation"
    xlsx="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    docx="application/vnd.openxmlformats-officedocument.wordprocessingml.document"
    rar="application/vnd.rar"
    vsd="application/vnd.visio"
    _7z="application/x-7z-compressed"
    abw="application/x-abiword"
    bz="application/x-bzip"
    bz2="application/x-bzip2"
    cda="application/x-cdf"
    csh="application/x-csh"
    arc="application/x-freearc"
    xhtml="application/xhtml+xml"
    php="application/x-httpd-php"
    xml="application/xml"
    sh="application/x-sh"
    swf="application/x-shockwave-flash"
    tar="application/x-tar"
    zip="application/zip"
    aac="audio/aac"
    mid="audio/midi audio/x-midi"
    midi="audio/midi audio/x-midi"
    mp3="audio/mpeg"
    oga="audio/ogg"
    opus="audio/opus"
    wav="audio/wav"
    weba="audio/webm"
    otf="font/otf"
    ttf="font/ttf"
    woff="font/woff"
    woff2="font/woff2"
    bmp="image/bmp"
    gif="image/gif"
    jpeg="image/jpeg"
    jpg="image/jpeg"
    png="image/png"
    svg="image/svg+xml"
    tif ="image/tiff"
    tiff="image/tiff"
    ico="image/vnd.microsoft.icon"
    webp="image/webp"
    ics="text/calendar"
    css="text/css"
    csv="text/csv"
    htm ="text/html"
    html="text/html"
    mjs="text/javascript"
    js="text/javascript"
    txt="text/plain"
    _3gp="video/3gpp"
    _3g2="video/3gpp2"
    ts="video/mp2t"
    mp4="video/mp4"
    mpeg="video/mpeg"
    ogv="video/ogg"
    webm="video/webm"
    avi="video/x-msvideo"
    eml = "message/rfc822"
    kml = 'application/vnd.google-earth.kml+xml'

    @classmethod
    def from_name(cls, name):
        try:
            resp = MIME_types[name].value
            return resp
        except:
            pass
        try:
            resp = MIME_types['_'+name].value
            return resp
        except:
            pass
        return None
    @classmethod
    def get_list(cls):
        resp = []
        for p in dir(MIME_types):
            attr = getattr(MIME_types, p)
            if not isinstance(attr, Enum):
                continue
            print(attr.name)
            key = attr.name
            if key[0]=='_':
                key = key[1:]
            resp.append(key)
        pass
        return resp

def get_dirs(directory, file_allows = ['xml']):
    file_allows = file_allows
    dirpath = Path(directory)
    assert dirpath.is_dir()
    file_list = []
    for x in dirpath.iterdir():
        if x.is_file():
            temp_filename, temp_file_extension = os.path.splitext(x)
            temp_file_extension = temp_file_extension.lower()[1:]
            if temp_file_extension in file_allows: 
                file_list.append(str(x))
        elif x.is_dir():
            file_list.extend(get_dirs(x,file_allows = file_allows))
    return file_list

def oFileIO(file = None):
    from urllib.parse import urlparse
    resp = None
    if not isinstance(file, str):
        try:
            if file.filename:
                content = file.stream.read()
                filename = file.filename
                image = BytesIO(content)
                file = FileStorage(stream = image)
                file.filename = filename
                resp = file
                return resp
        except ValueError as err:
            return resp
        return resp
    isPass = False
    s = str(file)
    temp_filename, temp_file_extension = os.path.splitext(s)
    temp_file_extension = temp_file_extension.lower()[1:]
    content_type  = MIME_types.from_name(temp_file_extension)

    filename = ''
    if s.startswith('http'):
        try:
            a = urlparse(s)
            filename = secure_filename(os.path.basename(a.path))
            _resp = requests.get(s)
            if _resp.ok:
                content = _resp.content
                isPass = True
        except ValueError as err:
            isPass = False
            print(err.args)
    elif os.path.isfile(s):
        try:
            f = open(s, 'rb')
            content = f.read()
            f.close()
            p = Path(s)
            filename = secure_filename(p.name)
            isPass = True
        except ValueError as err:
            isPass = False
            print(err.args)
    if isPass:
        image = BytesIO(content)
        file = FileStorage(stream = image, content_type = content_type)
        file.filename = filename
        # print(file.content_type, file.headers )
        resp = file
        return resp
    return resp

class oImageFile():
    def __init__(self, imgfile=None, b64image = None, train = False):
        self.file_io = None
        self.b64image = None
        self.cv2image = None
        self.face_locations = []
        self.max_face = []
        self.face_img = None
        self.sample = None
        self.id = 0
        self.prop = 0
        try:
            process_time('1. start open')
            if imgfile:
                file_io = oFileIO(imgfile)
                if file_io:
                    self.file_io = file_io
                    _content = file_io.stream.getvalue()
                    nparr = np.frombuffer(_content, dtype='uint8')
                    img_np = cv2.imdecode(nparr, -1)
                    if img_np is not None:
                        b64image = base64.b64encode(cv2.imencode('.png', img_np)[1]).decode()
                        self.cv2image = img_np
                        self.b64image = b64image
                    pass
            elif b64image:
                if isinstance(b64image, str):
                    npimg = base64.b64decode(b64image.encode())
                    image = BytesIO(npimg)
                    file = FileStorage(stream = image)
                    file.filename = 'temp.png'
                    self.file_io = file
                    npimg = np.frombuffer(npimg, dtype='uint8')
                    cv2image = cv2.imdecode(npimg, -1)
                    if cv2image is not None:
                        self.cv2image = cv2image
                        self.b64image = b64image
            process_time('end open')
        except Exception as e:
            if hasattr(e, 'message'):
                print('Error in read file: '+e.message)
            else:
                print('Error in read file: '+str(e))
            pass
        if self.cv2image is not None:
            img = base64.b64decode(self.b64image.encode())
            img = np.frombuffer(img, dtype='uint8')
            colorimg = cv2.imdecode(img, -1)
            grayimg = cv2.imdecode(img, 1)
            process_time('2. init DlibDetectorAndAligment')
            faces, face_img = DlibDetectorAndAligment().detect(img=colorimg)
            process_time('DlibDetectorAndAligment')
            if len(faces)>0:
                self.face_locations = faces
                max_face = max(faces, key=lambda face:((face[2]-face[0]) * (face[1]-face[3])))
                self.max_face = max_face
            if face_img is not None:
                self.face_img = face_img
                sample = SAMPLE.GetEmbeddingVggface(face_img)[0]
                process_time('3. GetEmbeddingVggface')
                self.sample = sample
                if not train:
                    ids, props = RECOGNIZER.predict(np.array([sample]))
                    process_time('4. RECOGNIZER')
                    id = ids[0] if ids[0] != 0 else 0
                    if id !=0:
                        self.id = id
                        self.prop = props[0]
            # faces = DETECTOR.detect(grayimg)
            # if len(faces) > 0:
            #     self.face_locations = faces
            #     max_face = max(faces, key=lambda face:((face[2]-face[0]) * (face[1]-face[3])))
            #     self.max_face = max_face
            #     top, right, bottom, left = max_face
            #     if bottom-top>244 and right-left>244:
            #         face_img = ALIGNER.align(colorimg, [left, top, right, bottom])
            #         self.face_img = face_img
            #         sample = SAMPLE.GetEmbeddingVggface(face_img)[0]
            #         self.sample = sample
            #         if not train:
            #             ids, props = RECOGNIZER.predict(np.array([sample]))
            #             id = ids[0] if ids[0] != 0 else 0
            #             if id !=0:
            #                 self.id = id
            #                 self.prop = props[0]




