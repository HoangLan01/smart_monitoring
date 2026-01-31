__author__ = 'osb holding jsc'

import os
from pathlib import Path
import base64
import pymongo
from pymongo import ReturnDocument
import gridfs
from enum import Enum
from io import BytesIO
from werkzeug.datastructures import FileStorage
from werkzeug.utils import secure_filename
from urllib.parse import urlparse


class CloudCameraConfig(object):
    FAKE = False
    # TODO Upgrade
    # mongodb_connect               = "mongodb://127.0.0.1:27017/"
    mongodb_connect                 = "mongodb://113.161.141.78:64017/"  
    # mongodb_connect                 = "mongodb://10.206.247.5:27017/"
    mongodb_database                = "cloudCamera"
    mongodb_counters_collection     = "counters"
    mongodb_eventid                 = "eventID"
    mongodb_inforid                 = "inforID"
    MAX_ITEMS_PER_COLLECTION        = 96000000

cfg = CloudCameraConfig()
mgclient = pymongo.MongoClient(cfg.mongodb_connect)
mgdb = mgclient[cfg.mongodb_database]
_max_items_per_collection = cfg.MAX_ITEMS_PER_COLLECTION

def oEventGetMg(id = 0):
    resp = {}
    id = int(id)
    try:
        collist = mgdb.list_collection_names()
        _index = str(int(int(id) / _max_items_per_collection))
        _collection = 'EventMetaData_'+str(_index)
        mgEventMetaData = mgdb[_collection]
        if _collection not in collist:
            # mgEventMetaData.create_index([("src", pymongo.TEXT)])
            mgEventMetaData.create_index('id', unique = False)
            mgEventMetaData.create_index('name', unique = False)
            mgEventMetaData.create_index('mmsi', unique = False)
            mgEventMetaData.create_index('imo', unique = False)
            mgEventMetaData.create_index('topic', unique = False)
            mgEventMetaData.create_index([("location", pymongo.GEOSPHERE)])
            mgEventMetaData.create_index('internal_date', unique = False)
            mgEventMetaData.create_index('date', unique = False)
            mgEventMetaData.create_index('time', unique = False)
            mgEventMetaData.create_index('lon', unique = False)
            mgEventMetaData.create_index('lat', unique = False)
            mgEventMetaData.create_index('cog', unique = False)
            mgEventMetaData.create_index('mv', unique = False)
            mgEventMetaData.create_index('EW', unique = False)
            mgEventMetaData.create_index('NS', unique = False)
            mgEventMetaData.create_index('navStatus', unique = False)
            mgEventMetaData.create_index('posMode', unique = False)
            mgEventMetaData.create_index('spd', unique = False)
            mgEventMetaData.create_index('status', unique = False)
            mgEventMetaData.create_index('error', unique = False)
            mgEventMetaData.create_index('gnss_date', unique = False)
            mgEventMetaData.create_index('yyyymmdd', unique = False)
            
        resp['mgEventMetaData']= mgEventMetaData
        
        _collection = 'FileData_' + str(_index)
        mgFileData = mgdb[_collection]
        if _collection not in collist:
            mgFileData.create_index('id', unique = False)
            mgFileData.create_index([("location", pymongo.GEOSPHERE)])
        resp['mgFileData']= mgFileData

        _collection = 'FileStorage_'+str(_index)+'.files'
        mgTargetFiles = mgdb[_collection]
        resp['mgFileFiles']= mgTargetFiles
        _collection = 'FileStorage_'+str(_index)
        mgTargetStorage = gridfs.GridFS(mgdb, collection=_collection)
        # dict_keys(['mgEventMetaData', 'mgFileData', 'mgFileFiles', 'mgFileStorage'])
        resp['mgFileStorage']= mgTargetStorage

        # LastedEventMetaData
        _collection = 'LastedEventMetaData'
        mgLastedEventMetaData = mgdb[_collection]
        if _collection not in collist:
            # mgEventMetaData.create_index([("src", pymongo.TEXT)])
            mgLastedEventMetaData.create_index('mmsi', unique = False)
            mgLastedEventMetaData.create_index('name', unique = False)
        resp['mgLastedEventMetaData']= mgLastedEventMetaData

        # company, mmsi, camera, gnss
        _collection = 'CompanyInformations'
        mgCompany = mgdb[_collection]
        if _collection not in collist:
            # mgEventMetaData.create_index([("src", pymongo.TEXT)])
            mgCompany.create_index('id', unique = False)
            mgCompany.create_index('name', unique = False)
            mgCompany.create_index('mmsi', unique = False)
            mgCompany.create_index('cameraname', unique = False)
            mgCompany.create_index('gnss', unique = False)
        resp['mgCompany']= mgCompany

        # AisInformations
        _collection = 'AisInformations'
        mgAis = mgdb[_collection]
        if _collection not in collist:
            # mgEventMetaData.create_index([("src", pymongo.TEXT)])
            mgAis.create_index('id', unique = False)
            mgAis.create_index('mmsi', unique = False)
            mgAis.create_index('imo', unique = False)
            mgAis.create_index('name', unique = False)
            mgAis.create_index('register_number', unique = False)
        resp['mgAis']= mgAis

        _collection = 'TextExtract'
        mgTextExtract = mgdb[_collection]
        if _collection not in collist:
            mgTextExtract.create_index('id', unique = False)
            mgTextExtract.create_index([("textExtract", pymongo.TEXT)])
        resp['mgTextExtract']= mgTextExtract
    except ValueError as err:
        print(err.args)
    # dict_keys(['mgEventMetaData', 'mgFileData', 'mgFileFiles', 'mgFileStorage', 'mgCompany'])
    return resp

mgs = oEventGetMg()
def oLastedEventUpdate(params={}):
    mmsi =''
    name = ''
    if 'mmsi' not in params or 'type' not in params:
        return False
    if params['type'] =='camera' and 'name' not in params:
        return False
    if params['type'] =='gnss':
        name = 'gnss'
    else:
        name = params['name']
        if name == 'gnss':
            return False
    mmsi = params['mmsi']
    mgLastedEventMetaData = mgs['mgLastedEventMetaData']
    query = { "mmsi": mmsi,  "name": name}
    req = mgLastedEventMetaData.find_one_and_update(query, { '$set': { "params" : params} }, return_document = ReturnDocument.AFTER)
    if req is None:
        oneEvent = {}
        oneEvent['mmsi'] = mmsi
        oneEvent['name'] = name
        oneEvent['params'] = params
        mgLastedEventMetaData.insert_one(oneEvent)
        return True
    else:
        return True

def oEventRecreateIndex(id = 0):
    resp = {}
    id = int(id)
    try:
        collist = mgdb.list_collection_names()
        _index = str(int(int(id) / _max_items_per_collection))
        _collection = 'EventMetaData_'+str(_index)
        mgEventMetaData = mgdb[_collection]
        if _collection in collist:
            # mgEventMetaData.create_index([("src", pymongo.TEXT)])
            mgEventMetaData.create_index('id', unique = False)
            mgEventMetaData.create_index('name', unique = False)
            mgEventMetaData.create_index('mmsi', unique = False)
            mgEventMetaData.create_index('imo', unique = False)
            mgEventMetaData.create_index('topic', unique = False)
            mgEventMetaData.create_index([("location", pymongo.GEOSPHERE)])
            mgEventMetaData.create_index('internal_date', unique = False)
            mgEventMetaData.create_index('date', unique = False)
            mgEventMetaData.create_index('time', unique = False)
            mgEventMetaData.create_index('lon', unique = False)
            mgEventMetaData.create_index('lat', unique = False)
            mgEventMetaData.create_index('cog', unique = False)
            mgEventMetaData.create_index('mv', unique = False)
            mgEventMetaData.create_index('EW', unique = False)
            mgEventMetaData.create_index('NS', unique = False)
            mgEventMetaData.create_index('navStatus', unique = False)
            mgEventMetaData.create_index('posMode', unique = False)
            mgEventMetaData.create_index('spd', unique = False)
            mgEventMetaData.create_index('status', unique = False)
            mgEventMetaData.create_index('error', unique = False)
            mgEventMetaData.create_index('gnss_date', unique = False)
            mgEventMetaData.create_index('yyyymmdd', unique = False)
            
        resp['mgEventMetaData']= mgEventMetaData
        
        _collection = 'FileData_' + str(_index)
        mgFileData = mgdb[_collection]
        if _collection not in collist:
            mgFileData.create_index('id', unique = False)
            mgFileData.create_index([("location", pymongo.GEOSPHERE)])
        resp['mgFileData']= mgFileData

        _collection = 'FileStorage_'+str(_index)+'.files'
        mgTargetFiles = mgdb[_collection]
        resp['mgFileFiles']= mgTargetFiles
        _collection = 'FileStorage_'+str(_index)
        mgTargetStorage = gridfs.GridFS(mgdb, collection=_collection)
        # dict_keys(['mgEventMetaData', 'mgFileData', 'mgFileFiles', 'mgFileStorage'])
        resp['mgFileStorage']= mgTargetStorage

        

        # company, mmsi, camera, gnss
        _collection = 'CompanyInformations'
        mgCompany = mgdb[_collection]
        if _collection not in collist:
            # mgEventMetaData.create_index([("src", pymongo.TEXT)])
            mgCompany.create_index('id', unique = False)
            mgCompany.create_index('name', unique = False)
            mgCompany.create_index('mmsi', unique = False)
            mgCompany.create_index('cameraname', unique = False)
            mgCompany.create_index('gnss', unique = False)
        resp['mgCompany']= mgCompany

        # AisInformations
        _collection = 'AisInformations'
        mgAis = mgdb[_collection]
        if _collection not in collist:
            # mgEventMetaData.create_index([("src", pymongo.TEXT)])
            mgAis.create_index('id', unique = False)
            mgAis.create_index('mmsi', unique = False)
            mgAis.create_index('imo', unique = False)
            mgAis.create_index('name', unique = False)
            mgAis.create_index('register_number', unique = False)
        resp['mgAis']= mgAis
    except ValueError as err:
        print(err.args)
    # dict_keys(['mgEventMetaData', 'mgFileData', 'mgFileFiles', 'mgFileStorage', 'mgCompany'])
    return resp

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
    avix="video/x-msvideo"
    eml = "message/rfc822"
    efrstm = "audio/efrstm"
    av = "video/av"
    avi = "video/avi"
    unknown = "application/unknown"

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

def GetFileInfor(file):
    resp = {}
    s = str(file)
    isPass = False
    resp['mime_type'] = None
    if s.startswith('http'):
        try:
            a = urlparse(s)
            filename = secure_filename(os.path.basename(a.path))
            resp['filename'] = filename
            isPass = True
        except ValueError as err:
            isPass = False
            print(err.args)
    else:
        try:
            p = Path(s)
            filename = secure_filename(p.name)
            resp['filename'] = filename
            isPass = True
        except ValueError as err:
            isPass = False
            print(err.args)
    if 'filename' in resp:
        try:
            filename, file_extension = os.path.splitext(resp['filename'])
            file_extension = file_extension.lower()[1:]
            # print(file_extension)
            resp['mime_type']  = MIME_types.from_name(file_extension)
            resp['extention']  = file_extension
        except ValueError as err:
            isPass = False
            print(err.args)   
    return resp


def oEventID():
    resp = None
    try:
        _collection = cfg.mongodb_counters_collection
        mycol = mgdb[_collection]
        sequenceName = cfg.mongodb_eventid
        req = mycol.find_one_and_update({"_id": sequenceName}, {"$inc":{"sequence_value":1}},upsert= True)
        if req is None:
            req = mycol.find_one_and_update({"_id": sequenceName}, {"$inc":{"sequence_value":1}},upsert= True)
        if req:
            return req['sequence_value']
    except ValueError as err:
        print(err.args)
    return resp

def oEventGetCurrentID():
    _collection = cfg.mongodb_counters_collection
    mycol = mgdb[_collection]
    sequenceName = cfg.mongodb_eventid
    mycol = mgdb[_collection]
    req = mycol.find_one({"_id": sequenceName})
    return(int(req['sequence_value']))


def oInforID():
    resp = None
    try:
        _collection = cfg.mongodb_counters_collection
        mycol = mgdb[_collection]
        sequenceName = cfg.mongodb_inforid
        req = mycol.find_one_and_update({"_id": sequenceName}, {"$inc":{"sequence_value":1}},upsert= True)
        if req is None:
            req = mycol.find_one_and_update({"_id": sequenceName}, {"$inc":{"sequence_value":1}},upsert= True)
        if req:
            return req['sequence_value']
    except ValueError as err:
        print(err.args)
    return resp

def oInforGetCurrentID():
    _collection = cfg.mongodb_counters_collection
    mycol = mgdb[_collection]
    sequenceName = cfg.mongodb_inforid
    mycol = mgdb[_collection]
    req = mycol.find_one({"_id": sequenceName})
    return(int(req['sequence_value']))