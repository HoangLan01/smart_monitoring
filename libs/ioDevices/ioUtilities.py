__author__ = 'osb holding jsc'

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
import os.path as path
import shutil

_basedir = None
try:
    basedir = os.path.abspath(os.path.dirname(__file__))
except:
    basedir = os.getcwd()

_basedir = Path(basedir).parent.parent

class ioDevice():
    def __init__(self, baseDir = 'ioStore', dirs='logs', path=None, umask=0o022,  id = None, gzip='txt text json xml'.split(), image='png jpg'.split(), lifespan = 900):
        self.path = None
        self.config = None
        self.embbeded = None
        self.embbededByID = None
        self.id = None
        if path is None:
            path = os.path.join(_basedir, baseDir)
        if not os.path.exists(path):
            Path(path).mkdir(parents=True, exist_ok=True)
        self.rootpath = path
        path = os.path.join(path, dirs)
        self.config = os.path.join(self.rootpath, 'config.ini')
        self.backupconfig = os.path.join(self.rootpath, 'config.ini.bak')
        if not os.path.exists(path):
            Path(path).mkdir(parents=True, exist_ok=True)
        self.path = path
        if not os.path.exists(self.config ) and os.path.exists(self.backupconfig ):
            src = self.backupconfig
            dst = self.config
            shutil.copyfile(src, dst)

        if os.path.exists(self.config ) and not os.path.exists(self.backupconfig ):
            src = self.config
            dst = self.backupconfig
            shutil.copyfile(src, dst)

        if not os.path.exists(self.config ):
            for _i in range(0,5):
                if os.path.exists(self.config ):
                    break
                print('waiting ...', _i)
                time.sleep(1)
        if not os.path.exists(self.config ):
            config = ConfigParser()
            # sequence
            session = 'sequence'
            key  = 'id'
            value = 0
            if session not in config: config.add_section(session)
            config.set(session, key, str(value))

            # # MQTT parameters
            session = 'mqtt'
            key  = 'broker'
            value = '113.161.141.78'
            if session not in config: config.add_section(session)
            config.set(session, key, str(value))

            session = 'mqtt'
            key  = 'port'
            value = 41883
            if session not in config: config.add_section(session)
            config.set(session, key, str(value))

            session = 'mqtt'
            key  = 'username'
            value = 'admin'
            if session not in config: config.add_section(session)
            config.set(session, key, str(value))

            session = 'mqtt'
            key  = 'password'
            value = 'qaz!@#WSX'
            if session not in config: config.add_section(session)
            config.set(session, key, str(value))

            # # ship parameters
            session = 'ship'
            key  = 'owner'
            value = 'noname'
            if session not in config: config.add_section(session)
            config.set(session, key, str(value))

            session = 'ship'
            key  = 'imo'
            value = '0000000'
            if session not in config: config.add_section(session)
            config.set(session, key, str(value))

            session = 'ship'
            key  = 'mmsi'
            value = '000000000'
            if session not in config: config.add_section(session)
            config.set(session, key, str(value))

            # camera 
            session = 'camera'
            key  = 'mode'
            value = 'manual'
            if session not in config: config.add_section(session)
            config.set(session, key, str(value))

            # camera 
            session = 'camera'
            key  = 'current_id'
            value = 0
            if session not in config: config.add_section(session)
            config.set(session, key, str(value))


            # camera 
            session = 'camera'
            key  = 'width'
            value = 640
            if session not in config: config.add_section(session)
            config.set(session, key, str(value))

            # camera 
            session = 'camera'
            key  = 'waiting'
            value = 120
            if session not in config: config.add_section(session)
            config.set(session, key, str(value))

            # camera 
            session = 'camera'
            key  = 'srcs'
            value = '0 0'
            if session not in config: config.add_section(session)
            config.set(session, key, str(value))

            # gnss 
            session = 'gnss'
            key  = 'gnssport'
            value = '/dev/ttyUSB0'
            if session not in config: config.add_section(session)
            config.set(session, key, str(value))

            session = 'gnss'
            key  = 'waiting'
            value = 60
            if session not in config: config.add_section(session)
            config.set(session, key, str(value))

            with open(self.config, 'w') as configfile:
                config.write(configfile)

        self.seq = self.getSequence()

        if id is not None:
            self.id = int(id)
            path = os.path.join(path, str(id))
            if not os.path.exists(path):
                Path(path).mkdir(parents=True, exist_ok=True)

        if not os.path.exists(path):
            Path(path).mkdir(parents=True, exist_ok=True)
        self.cachepath = path
        self.umask = int(umask)
        self.dirs = dirs
        self.gzip = [format.lower() for format in gzip]
        self.image = [format.lower() for format in image]
        self.lifespan = lifespan
    
    def getConfig(self, new = False):
        if self.path is None or self.config is None:
            return None
        config = ConfigParser()
        config.read(self.config)
        return config
    
    def getSequence(self, new = False):
        if self.path is None or self.config is None:
            return None
        config = ConfigParser()
        config.read(self.config)
        try:
            seq = config.getint('sequence', 'id')
        except ConfigParser.NoOptionError:
            seq = 0
            try:
                config.add_section('sequence')
            except ConfigParser.DuplicateSectionError:
                pass
            config.set('sequence', 'id', '0')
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
    
    def getCurrentCamera(self, next = False, setMode = None, main = False, camId = None):
        resp = {}
        params = {}
        params['mode'] = 'manual'
        params['current_id'] = 0
        params['width'] = 640
        params['waiting'] = 120
        params['srcs'] = '0 0'

        isSave = False
        if self.path is None or self.config is None:
            return None
        config = ConfigParser()
        config.read(self.config)
        session = 'camera'
        if session not in config: config.add_section(session)
        for key, value in params.items():
            if key not in config[session]: 
                config.set(session, key, str(value))
                isSave = True

        key = 'mode'
        mode = config[session][key]
        if mode not in ['manual','automatic']:
            config.set(session, key, 'manual')
            isSave = True

        for key, value in params.items():
            try:
                resp[key] = int(config[session][key])
            except ValueError:
                resp[key] = config[session][key]

        cams = []
        for _cam in resp['srcs'].split(' '):
            try:
                cams.append(int(_cam))
            except ValueError:
                cams.append(_cam)

        resp['cams'] = cams

        if main is True:
            resp['cam'] = resp['cams'][0]
            if isSave:
                with open(self.config, 'w') as configfile:
                    config.write(configfile)
            return resp
        
        mode = setMode
        key = 'mode'
        if mode is not None:
            mode = str(mode)
            if mode in ['manual','automatic']:
                config.set(session, key, mode)
                resp['mode'] = mode
                isSave = True

        key = 'current_id'
        if len(resp['cams'])<2:
            if isSave:
                with open(self.config, 'w') as configfile:
                    config.write(configfile)
            resp[key] = None
            return resp
        else:
            if resp[key]> len(resp['cams'])-1:
                resp[key] = 1
                isSave = True

        if resp['mode'] == 'manual' and camId is not None:
            try:
                camId = int(camId)
            except ValueError:
                camId = 1
                pass
            if camId> len(resp['cams'])-1:
                camId = 1
            config.set(session, key, str(camId))
            resp[key] = camId
            isSave = True

        if resp['mode'] == 'automatic' and camId is not None:
            try:
                camId = int(camId)
            except ValueError:
                camId = 1
                pass
            if camId> len(resp['cams'])-1:
                camId = 1
            camId = camId-1
            if camId ==0:
                camId = len(resp['cams'])-1
            config.set(session, key, str(camId))
            resp[key] = camId
            isSave = True
        
        if resp['mode'] == 'manual':
            if resp[key]==0:
                resp[key] = 1
                config.set(session, key, '1')
                isSave = True
            if isSave:
                with open(self.config, 'w') as configfile:
                    config.write(configfile)

            resp['cam'] = resp['cams'][resp['current_id']]
            return resp
        
        if resp['mode'] == 'automatic' and next:
            try:
                camId = int(resp[key])+1
            except ValueError:
                camId = 1
                pass
            if camId> len(resp['cams'])-1:
                camId = 1
            config.set(session, key, str(camId))
            resp[key] = camId
            isSave = True
        
        if resp['mode'] == 'automatic':
            # print(resp)
            if isSave:
                with open(self.config, 'w') as configfile:
                    config.write(configfile)
            resp['cam'] = resp['cams'][resp['current_id']]
            return resp
        
        return None

    def getGNSS(self):
        resp = {}
        params = {}
        params['gnssport'] = '/dev/ttyUSB0'
        params['waiting'] = 120
        isSave = False
        if self.path is None or self.config is None:
            return None
        config = ConfigParser()
        config.read(self.config)
        session = 'gnss'
        if session not in config: config.add_section(session)
        for key, value in params.items():
            if key not in config[session]: 
                config.set(session, key, str(value))
                isSave = True
        for key, value in params.items():
            try:
                resp[key] = int(config[session][key])
            except ValueError:
                resp[key] = config[session][key]
        if isSave:
            with open(self.config, 'w') as configfile:
                config.write(configfile)
        return resp
    # [ship]
    # owner = noname
    # imo = 0000000
    # mmsi = 000000000        
    
    def getShip(self):
        resp = {}
        params = {}
        params['owner'] = 'noname'
        params['imo'] = 0000000
        params['mmsi'] = 000000000
        isSave = False
        if self.path is None or self.config is None:
            return None
        config = ConfigParser()
        config.read(self.config)
        session = 'ship'
        if session not in config: config.add_section(session)
        for key, value in params.items():
            if key not in config[session]: 
                config.set(session, key, str(value))
                isSave = True
        for key, value in params.items():
            try:
                resp[key] = int(config[session][key])
            except ValueError:
                resp[key] = config[session][key]
        if isSave:
            with open(self.config, 'w') as configfile:
                config.write(configfile)
        return resp
    
    def getMQTT(self, type = 'camera'):
        resp = {}
        params = {}
        params['broker'] = '113.161.141.78'
        params['port'] = 41883
        params['username'] = 'admin'
        params['password'] = 'qaz!@#WSX'
        isSave = False
        if self.path is None or self.config is None:
            return None
        config = ConfigParser()
        config.read(self.config)
        session = 'mqtt'
        if session not in config: config.add_section(session)
        for key, value in params.items():
            if key not in config[session]: 
                config.set(session, key, str(value))
                isSave = True
        for key, value in params.items():
            try:
                resp[key] = int(config[session][key])
            except ValueError:
                resp[key] = config[session][key]
        if isSave:
            with open(self.config, 'w') as configfile:
                config.write(configfile)
        ship = self.getShip()
        resp['topic'] = ship['owner']+'/'+type
        resp['mmsi'] = ship['mmsi']
        resp['imo'] = ship['imo']
        return resp
    
    def getResend(self):
        resp = {}
        params = {}
        params['waiting'] = 10
        params['lifespan'] = 3600*48
        isSave = False
        if self.path is None or self.config is None:
            return None
        config = ConfigParser()
        config.read(self.config)
        session = 'sesend'
        if session not in config: config.add_section(session)
        for key, value in params.items():
            if key not in config[session]: 
                config.set(session, key, str(value))
                isSave = True
        for key, value in params.items():
            try:
                resp[key] = int(config[session][key])
            except ValueError:
                resp[key] = config[session][key]
        if isSave:
            with open(self.config, 'w') as configfile:
                config.write(configfile)
        return resp

    def getParam(self, section = 'camera', name = '', new = None):
        if self.path is None or self.config is None:
            return None
        config = ConfigParser()
        config.read(self.config)
        try:
            seq = config.getint('sequence', 'id')
        except ConfigParser.NoOptionError:
            seq = 0
            try:
                config.add_section('sequence')
            except ConfigParser.DuplicateSectionError:
                pass
            config.set('sequence', 'id', '0')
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
                pass

    def getDirs(self, directory = None, file_allows = ['png', 'bin', 'gps']):
        resend = self.getResend()
        lifespan = int(resend['lifespan'])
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
                        if temp_file_extension in file_allows: 
                            file_list.append({'seq':int(Path(str(temp_filename)).stem),'filename':str(x), 'lifespan':time.time()-path.getmtime(x)<lifespan})
                        else:
                            pass
                            # file_list.append(str(x))
                    except:
                        pass
            elif x.is_dir():
                file_list.extend(self.getDirs(directory=x,file_allows = file_allows))
        return file_list

    def is_file_older_than_x_days(self, file, days=1): 
        file_time = path.getmtime(file) 
        # Check against 24 hours 
        return ((time.time() - file_time) / 3600 > 24*days)
    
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
