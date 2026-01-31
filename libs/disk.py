import os
import sys
import time
import gzip
import numpy as np
import pickle

from tempfile import mkstemp
from os.path import isdir, exists, dirname, basename, join as pathjoin
from pathlib import Path
from configparser import ConfigParser
import base64

_basedir = None
try:
    basedir = os.path.abspath(os.path.dirname(__file__))
except:
    basedir = os.getcwd()

_basedir = Path(basedir).parent

class oDisk():
    def __init__(self, dirs='camera', path=None, umask=0o022,  id = None, gzip='txt text json xml'.split(), image='png jpg'.split(), lifespan = 900):
        self.path = None
        self.config = None
        self.embbeded = None
        self.embbededByID = None
        self.id = None
        if path is None:
            path = os.path.join(_basedir, 'ImageStore')
        if not os.path.exists(path):
            Path(path).mkdir(parents=True, exist_ok=True)
        path = os.path.join(path, dirs)
        if not os.path.exists(path):
            Path(path).mkdir(parents=True, exist_ok=True)
        self.path = path
        self.config = os.path.join(path, 'config.ini')
        if dirs =='faceid':
            self.embbeded = os.path.join(path, 'vggface_embedded.pickle')
            if not os.path.exists(self.embbeded ):
                X = []
                y = []
                X.append(np.full((2048), 0.0))
                y.append(0)
                zipped = list(zip(y, X))
                zipped = sorted(zipped, key=lambda x: x[0])
                y, X = zip(*zipped)
                data = {"encodings": X, "ids": y}
                f = open(self.embbeded, "wb")
                f.write(pickle.dumps(data))
                f.close()
        if not os.path.exists(self.config ):
            config = ConfigParser()
            config.add_section('sequence')
            config.set('sequence', 'id', '0')
            with open(self.config, 'w') as configfile:
                config.write(configfile)
        self.seq = self.getSequence()
        if id is not None:
            self.id = int(id)
            path = os.path.join(path, str(id))
            if not os.path.exists(path):
                Path(path).mkdir(parents=True, exist_ok=True)
            if dirs =='faceid':
                self.embbededByID = os.path.join(path, 'vggface.embedded')
                if not os.path.exists(self.embbededByID ):
                    X = []
                    y = []
                    X.append(np.full((2048), 0.0))
                    y.append(0)
                    zipped = list(zip(y, X))
                    zipped = sorted(zipped, key=lambda x: x[0])
                    y, X = zip(*zipped)
                    data = {"encodings": X, "ids": y}
                    f = open(self.embbededByID, "wb")
                    f.write(pickle.dumps(data))
                    f.close()

        if not os.path.exists(path):
            Path(path).mkdir(parents=True, exist_ok=True)
        self.cachepath = path
        self.umask = int(umask)
        self.dirs = dirs
        self.gzip = [format.lower() for format in gzip]
        self.image = [format.lower() for format in image]
        self.lifespan = lifespan
        
    
    def getSequence(self, new = False):
        if self.path is None or self.config is None:
            return None
        config = ConfigParser()
        config.read(self.config)
        seq = config.getint('sequence', 'id')
        if new:
            seq+=1
            try:
                config.set('sequence', 'id', str(seq))
                with open(self.config, 'w') as configfile:
                    config.write(configfile)
            except:
                pass
        self.seq = seq
        return seq
    
    def _is_compressed(self, format):
        return format.lower() in self.gzip

    def _is_image(self, format):
        return format.lower() in self.image
    
    def _filepath(self, format='png', seq = None):
        if seq is None:
            seq = self.seq
        if self.dirs    == 'faceid':
            filepath = os.path.join(self.cachepath, str(seq)+"."+format)
        elif self.dirs  == 'camera':
            filepath = os.path.join(self.cachepath, str(seq)+"."+format)
        elif self.dirs  == 'checkin':
            filepath = os.path.join(self.cachepath, str(seq)+"."+format)
        else:
            filepath = os.path.join(self.cachepath, str(seq)+"."+format)
            pass
        return filepath

    def remove(self, format='png', seq = None):
        if seq is None:
            seq = self.seq
        fullpath = self._filepath(format=format, seq = seq)
        try:
            os.remove(fullpath)
        except OSError as e:
            # errno=2 means that the file does not exist, which is fine
            if e.errno != 2:
                raise

    def getDirs(self, directory = None, file_allows = ['png']):
        if directory is None:
            directory = self.cachepath
        file_allows = file_allows
        dirpath = Path(directory)
        assert dirpath.is_dir()
        file_list = []
        for x in dirpath.iterdir():
            if x.is_file():
                temp_filename, temp_file_extension = os.path.splitext(x)
                temp_file_extension = temp_file_extension.lower()[1:]
                if temp_file_extension in file_allows:
                    try:
                        if temp_file_extension=='png': 
                            file_list.append({'seq':int(Path(str(temp_filename)).stem),'filename':str(x)})
                        else:
                            file_list.append(str(x))
                    except:
                        pass
            elif x.is_dir():
                file_list.extend(self.getDirs(directory=x,file_allows = file_allows))
        return file_list

    def getImages(self):
        arrayFiles = self.getDirs()
        seqs = [x['seq'] for x in arrayFiles]
        files = [x['filename'] for x in arrayFiles]
        encoded_strings = []
        for file in files:
            with open(file, "rb") as image_file:
                encoded_string = base64.b64encode(image_file.read()).decode()
                encoded_strings.append(encoded_string)
        return encoded_strings
    
    def cleanDirs(self):
        resp = False
        arrayFiles = self.getDirs()
        seqs = [x['seq'] for x in arrayFiles]
        files = [x['filename'] for x in arrayFiles]
        encoded_strings = []
        for seq in seqs:
            resp = True
            self.remove(seq=seq)

        # clean vgg_face.embbeded
        if self.dirs =='faceid':
            X = []
            y = []
            X.append(np.full((2048), 0.0))
            y.append(0)
            zipped = list(zip(y, X))
            zipped = sorted(zipped, key=lambda x: x[0])
            y, X = zip(*zipped)
            data = {"encodings": X, "ids": y}
            f = open(self.embbededByID, "wb")
            f.write(pickle.dumps(data))
            f.close()
            pass
        return resp
    
    def train(self):
        resp = False
        if self.dirs !='faceid':
            return resp
        files = self.getDirs(file_allows=['embedded'])
        if len(files)==0:
            return resp
        X = []
        y = []
        for file in files:
            data_embedded = pickle.loads(open(file, "rb").read())
            y += list(data_embedded['ids'])
            X += list(data_embedded['encodings'])
        zipped = list(zip(y, X))
        zipped = sorted(zipped, key=lambda x: x[0])
        y, X = zip(*zipped)
        data = {"encodings": X, "ids": y}
        print(len(X), len(y), y)
        knownEncodings = np.array(X)
        f = open(self.embbeded, "wb")
        f.write(pickle.dumps(data))
        f.close()
        from libs.face_recognition.oFaceUtils import oVggFaceUtils
        oVggFaceUtils().CreateNmslibIndex(knownEncodings, data=data)
        pass
        resp = True
        return resp

        
    def read(self, format='png', seq = None):
        if seq is None:
            seq = self.seq
        fullpath = self._filepath(format=format, seq = seq)
        if not exists(fullpath):
            return None
        body = open(fullpath, 'rb').read()
        return body
    
    def reads(self, format='png'):

        pass
    
    def save(self, body, format='png', seq = None):
        if seq is None:
            seq = self.seq
        fullpath = self._filepath(format=format, seq = seq)
        suffix = '.' + format.lower()
        fh, tmp_path = mkstemp(dir=self.cachepath, suffix=suffix)
        os.write(fh, body)
        os.close(fh)
        try:
            os.rename(tmp_path, fullpath)
        except OSError:
            os.unlink(fullpath)
            os.rename(tmp_path, fullpath)
        os.chmod(fullpath, 0o666&~self.umask)
    
    def addSample(self, sample):
        resp = False
        if self.dirs !='faceid' or self.id is None or self.embbededByID is None:
            print('x1', self.dirs, self.id, self.embbededByID)
            return resp
        id = self.id
        embedding_path = self.embbededByID
        if not os.path.isfile(embedding_path):
            print('x2')
            return resp
        data_embedded = pickle.loads(open(embedding_path, "rb").read())
        y = list(data_embedded['ids'])
        X = list(data_embedded['encodings'])
        X.append(sample)
        y.append(id)
        zipped = list(zip(y, X))
        zipped = sorted(zipped, key=lambda x: x[0])
        y, X = zip(*zipped)
        data = {"encodings": X, "ids": y}
        f = open(embedding_path, "wb")
        f.write(pickle.dumps(data))
        f.close()
        resp = True
        return resp

class KnownUnknown(Exception):
    """ There are known unknowns. That is to say, there are things that we now know we don't know.

        This exception gets thrown in a couple places where common mistakes are made.
    """
    pass
