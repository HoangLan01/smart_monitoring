import pymongo
from pymongo import ReturnDocument
import gridfs
# from ocim import mgdb
from libs.cloudCameras import CloudCameraConfig
cfg = CloudCameraConfig()
mongodb_connect = cfg.mongodb_connect


import pymongo
mgclient = pymongo.MongoClient(cfg.mongodb_connect)
mgdb = mgclient[cfg.mongodb_database]

import os
from werkzeug.datastructures import FileStorage
from werkzeug.utils import secure_filename
from io import BytesIO
import requests
from pathlib import Path

from enum import Enum
from datetime import datetime
import time
from decimal import Decimal
from libs.cloudCameras import MIME_types, oEventGetMg, oInforID

def mgFile():
    resp = oEventGetMg()
    return resp

def oFileIO(file = None):
    from urllib.parse import urlparse
    resp = None
    if not isinstance(file, str):
        try:
            if file.filename:
                s = str(file.filename)
                temp_filename, temp_file_extension = os.path.splitext(s)
                temp_file_extension = temp_file_extension.lower()[1:]
                content_type  = MIME_types.from_name(temp_file_extension)
                content = file.stream.read()
                filename = file.filename
                image = BytesIO(content)
                file = FileStorage(stream = image, content_type = content_type)
                # image.close()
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

def mgFileSave(id=None, file = None):
    resp = None
    if id is None or file is None:
        return resp
    _fileIO = oFileIO(file=file)
    if _fileIO is None:
        return resp
    mgs = mgFile()
    mgData = mgs['mgFileData']
    mgFiles = mgs['mgFileFiles']
    mgStorage = mgs['mgFileStorage']
    query = {'id':id}
    event = mgData.find_one(query)
    if event:
        return False
    filename_origin = _fileIO.filename
    temp_filename, temp_file_extension = os.path.splitext(filename_origin)
    temp_file_extension = temp_file_extension.lower()[1:]
    contentType = None
    contentType = MIME_types.from_name(temp_file_extension)
    _content = _fileIO.stream.getvalue()
    req = mgStorage.put(_content,filename=filename_origin,contentType=contentType,id = id)
    inserted_id = str(req)
    params = {}
    params['id'] = id
    params['inserted_id'] = inserted_id
    params['filename'] = filename_origin
    params['contentType'] = contentType
    print(params)
    req = mgData.insert_one(params)
    return True

def mgFileFind(id=None):
    resp = None
    if id is None:
        return resp
    id = int(id)
    mgs = mgFile()
    mgData = mgs['mgFileData']
    mgFiles = mgs['mgFileFiles']
    mgStorage = mgs['mgFileStorage']
    query = {'id':id}
    event = mgData.find_one(query)
    if event:
        resp = {}
        resp['id'] = event['id']
        resp['filename'] = event['filename']
        resp['contentType'] = event['contentType']
        resp['inserted_id'] = event['inserted_id']
        from bson import ObjectId
        _id = event['inserted_id']
        grid_fs_file = mgStorage.find_one({'_id': ObjectId(_id)})
        if grid_fs_file:
            content = grid_fs_file.read()
            image = BytesIO(content)
            file = FileStorage(stream = image)
            file.filename = event['filename']
            resp['file'] = file
        return resp
    return resp

def mgLocationSave(id=None, lon =None, lat = None, file = None):
    from geojson import Point
    resp = None
    if id is None or lon is None or lat is None:
        return resp
    mgs = mgFile()
    mgData = mgs['mgFileData']
    mgFiles = mgs['mgFileFiles']
    mgStorage = mgs['mgFileStorage']
    query = {'id':id}
    event = mgData.find_one(query)
    inserted_id = None
    if event:
        return False
    if file is not None:
        _fileIO = oFileIO(file=file)
        if _fileIO is not None:
            filename_origin = _fileIO.filename
            temp_filename, temp_file_extension = os.path.splitext(filename_origin)
            temp_file_extension = temp_file_extension.lower()[1:]
            contentType = None
            contentType = MIME_types.from_name(temp_file_extension)
            _content = _fileIO.stream.getvalue()
            req = mgStorage.put(_content,filename=filename_origin,contentType=contentType,id = id)
            inserted_id = str(req)
    params = {}
    params['id'] = id
    if inserted_id is not None:
        params['inserted_id'] = inserted_id
        params['filename'] = filename_origin
        params['contentType'] = contentType
    print(Point((float(lon), float(lat)))['coordinates'])
    params['location'] = { 'type': "Point", 'coordinates': Point((float(lon), float(lat)))['coordinates'] }
    req = mgData.insert_one(params)
    if req:
        return str(req.inserted_id)
    else:
        return False
    
# dict_keys(['mgEventMetaData', 'mgFileData', 'mgFileFiles', 'mgFileStorage', 'mgCompany'])
def mgCompanyInformations():
    resp = {}
    mgs = mgFile()
    mgCompany = mgs['mgCompany']
    # .sort([("field1", pymongo.ASCENDING), ("field2", pymongo.DESCENDING)])
    items = mgCompany.find().sort([("cameraname", pymongo.ASCENDING)]).limit(1000)
    for item in items:
        if 'name' in item:
            if item['name'] not in resp:
                resp[item['name']] = {}
            if 'mmsi' in item:
                if item['mmsi'] not in resp[item['name']] :
                    resp[item['name']][item['mmsi']] = []
            if 'cameraname' in item:
                if item['cameraname'] not in resp[item['name']][item['mmsi']] :
                    resp[item['name']][item['mmsi']].append(item['cameraname'])
            if 'gnss' in item:
                if item['gnss'] not in resp[item['name']][item['mmsi']] :
                    resp[item['name']][item['mmsi']].append('gnss')

        # print(item)
    return resp

def mgCompanyFind(name=None, mmsi=None, cameraname=None, gnss = None):
    # mgCompany.create_index('id', unique = False)
    # mgCompany.create_index('name', unique = False)
    # mgCompany.create_index('mmsi', unique = False)
    # mgCompany.create_index('cameraname', unique = False)
    # mgCompany.create_index('gnss', unique = False)
    resp = None
    if name is None or mmsi is None:
        return resp
    if mmsi is None and cameraname is None and gnss is None:
        return resp
    mgs = mgFile()
    mgCompany = mgs['mgCompany']
    query = {}
    query['name'] = name
    query['mmsi'] = mmsi
    if cameraname is not None:
        query['cameraname'] = cameraname
    elif gnss is not None:
        query['gnss'] = 'gnss'

    event = mgCompany.find_one(query)
    if event:
        return event
    else:
        query['id'] = oInforID()
        req = mgCompany.insert_one(query)
        event = mgCompany.find_one(query)
        return event

# dict_keys(['mgEventMetaData', 'mgFileData', 'mgFileFiles', 'mgFileStorage', 'mgCompany'])
def mgGetLastInfor(name=None, mmsi=None, cameraname=None, gnss = None, raw = False):
    mgs = mgFile()
    resp = []
    raw_resp = []
    if raw == True and mmsi is not None:
        mgLastedEventMetaData = mgs['mgLastedEventMetaData']
        query = { "mmsi": mmsi}
        events = mgLastedEventMetaData.find(query).sort([("name", pymongo.ASCENDING)]).limit(1024)
        for event in events:
            try:
                _date = datetime.fromtimestamp(event['params']['gnss_date'])
                event['params']['date_strftime'] = _date.strftime("%Y-%m-%d %H:%M:%S")
                raw_resp.append(event['params'])
            except:
                pass
        return raw_resp

    CompanyInformations = mgCompanyInformations()
    {'x': {'x': ['haha']}, 'vietthuan': {574004330: ['gnss', 'cam2', 'cam1']}}
    del_keys = []
    if name is not None:
        keys = CompanyInformations.keys()
        for key in keys:
            if key != name:
                del_keys.append(key)
    for _del in del_keys:
        del CompanyInformations[_del]
    del_keys = []
    if mmsi is not None:
        names = CompanyInformations.keys()
        for x_name in names:
            for key in CompanyInformations[x_name].keys():
                if key != mmsi:
                    del_keys.append([x_name, key])
    for _del in del_keys:
        del CompanyInformations[_del[0]][_del[1]]
    params = []
    for _name, key in CompanyInformations.items():
        for _mmsi, _items in key.items():
            for _item in _items:
                params.append([_name, _mmsi, _item])
    
    mgEventMetaData = mgs['mgEventMetaData']
    for item in params:
        query = {}
        query['company'] = item[0]
        query['mmsi'] = item[1]
        if item[2] =='gnss':
            query['type'] = 'gnss'
        else:
            query['type'] = 'camera'
            query['name'] = item[2]
        query['gnss_date'] = {"$gt": datetime.now().timestamp()-3600*24*5}
        events = mgEventMetaData.find(query).sort([("gnss_date", pymongo.DESCENDING)]).limit(1)
        for event in events:
            _params = {}
            for key, value in event.items():
                _params[key] = value
            del _params['_id']
            _date = datetime.fromtimestamp(_params['gnss_date'])
            _params['date_strftime'] = _date.strftime("%Y-%m-%d %H:%M:%S")
            raw_resp.append(_params)
            if item[2] =='gnss':
                if isinstance(event['lat'], float) and isinstance(event['lon'], float):
                    resp.append([item[0], item[1], item[2], event['id'], event['lat'], event['lon'], event['EW'], event['NS'], event['cog'], event['spd'], event['date'], event['time'], _params])
            else:
                resp.append([item[0],item[1], item[2], event['id'], _params])
    if raw:
        return raw_resp
    return resp

def mgGnssRoute(name=None, mmsi=None):
    per_page = 360*12+1
    offset = 0
    resp = []
    if mmsi is None:
        return resp
    CompanyInformations = mgCompanyInformations()
    del_keys = []
    if name is not None:
        keys = CompanyInformations.keys()
        for key in keys:
            if key != name:
                del_keys.append(key)
    for _del in del_keys:
        del CompanyInformations[_del]
    del_keys = []
    if mmsi is not None:
        names = CompanyInformations.keys()
        for x_name in names:
            for key in CompanyInformations[x_name].keys():
                if key != mmsi:
                    del_keys.append([x_name, key])
    for _del in del_keys:
        del CompanyInformations[_del[0]][_del[1]]
    params = []
    for _name, key in CompanyInformations.items():
        for _mmsi, _items in key.items():
            for _item in _items:
                params.append([_name, _mmsi, _item])
    mgs = mgFile()
    mgEventMetaData = mgs['mgEventMetaData']
    gnss_date = datetime.now().timestamp()
    firstTime = True
    # return True
    for item in params:
        query = {}
        query['company'] = item[0]
        query['mmsi'] = item[1]
        if item[2] =='gnss':
            query['type'] = 'gnss'
            # print(query)
            # print(datetime.now().timestamp())
            events_count = mgEventMetaData.count_documents(query, skip=offset)
            # print(datetime.now().timestamp())
            # print(events_count)
            events_count = min(events_count, 360*24)
            # print(datetime.now().timestamp())
            for i_step in range(0, int(events_count/per_page)+1):
                print(i_step, datetime.now().timestamp())
                offset = i_step*per_page
                events = mgEventMetaData.find(query).sort([("gnss_date", pymongo.DESCENDING)]).skip(offset).limit(per_page)
                for event in events:
                    if event['type'] =='gnss':
                        if 'gnss_date' in event:
                            if isinstance(event['lat'], float) and isinstance(event['lon'], float):
                                if (gnss_date - event['gnss_date'])> 5*60 or firstTime:
                                    firstTime = False
                                    _params = {}
                                    for key, value in event.items():
                                        _params[key] = value
                                    resp.append([item[0], item[1], item[2], _params])
                                    gnss_date = event['gnss_date']
            # print(i_step, datetime.now().timestamp())
            resp = list(reversed(resp))
    return resp

def mgGetMetaInfors(name=None, mmsi=None):
    resp = []
    CompanyInformations = mgCompanyInformations()
    del_keys = []
    if name is not None:
        keys = CompanyInformations.keys()
        for key in keys:
            if key != name:
                del_keys.append(key)
    for _del in del_keys:
        del CompanyInformations[_del]
    del_keys = []
    if mmsi is not None:
        names = CompanyInformations.keys()
        for x_name in names:
            for key in CompanyInformations[x_name].keys():
                if key != mmsi:
                    del_keys.append([x_name, key])
    for _del in del_keys:
        del CompanyInformations[_del[0]][_del[1]]
    params = []
    for _name, key in CompanyInformations.items():
        for _mmsi, _items in key.items():
            for _item in _items:
                params.append([_name, _mmsi, _item])
    # print(params)
    mgs = mgFile()
    mgEventMetaData = mgs['mgEventMetaData']
    gnss_date = datetime.now().timestamp()
    for item in params:
        query = {}
        query['company'] = item[0]
        query['mmsi'] = item[1]
        events = mgEventMetaData.find(query).sort([("id", pymongo.DESCENDING)]).limit(200)
        for event in events:
            if event['type'] =='gnss':
                if 'gnss_date' in event:
                    if (gnss_date - event['gnss_date'])> 5*60:
                        resp.append([item[0],item[1], event['type'], event['id'], event['lat'], event['lon'], event['EW'], event['NS'], event['cog'], event['spd'], event['date'], event['time']])
                        gnss_date = event['gnss_date']
            else:
                resp.append([item[0],item[1], event['name'], event['id']])
    return resp

def mgGetSosInfors(name=None, mmsi=None):
    resp = []
    CompanyInformations = mgCompanyInformations()
    del_keys = []
    if name is not None:
        keys = CompanyInformations.keys()
        for key in keys:
            if key != name:
                del_keys.append(key)
    for _del in del_keys:
        del CompanyInformations[_del]
    del_keys = []
    if mmsi is not None:
        names = CompanyInformations.keys()
        for x_name in names:
            for key in CompanyInformations[x_name].keys():
                if key != mmsi:
                    del_keys.append([x_name, key])
    for _del in del_keys:
        del CompanyInformations[_del[0]][_del[1]]
    params = []
    for _name, key in CompanyInformations.items():
        for _mmsi, _items in key.items():
            for _item in _items:
                params.append([_name, _mmsi, _item])
    # print(params)
    mgs = mgFile()
    mgEventMetaData = mgs['mgEventMetaData']
    for item in params:
        query = {}
        query['company'] = item[0]
        query['mmsi'] = item[1]
        query['sos'] = 1
        events = mgEventMetaData.find(query).sort([("id", pymongo.DESCENDING)]).limit(200)
        for event in events:
            if event['type'] =='gnss':
                resp.append([item[0],item[1], event['type'], event['id'], event['lat'], event['lon'], event['EW'], event['NS'], event['cog'], event['spd'], event['date'], event['time']])

    return resp

def mgAisInformations():
    resp = {}
    mgs = mgFile()
    mgAis = mgs['mgAis']
    # .sort([("field1", pymongo.ASCENDING), ("field2", pymongo.DESCENDING)])
    items = mgAis.find().sort([("id", pymongo.ASCENDING)]).limit(1000)
    for item in items:
        try:
            _params = {}
            for key, value in item.items():
                _params[key] = value
            if 'mmsi' in item and 'name' in item:
                resp[int(item['mmsi'])] = _params
        except:
            pass
    return resp

def test():
    mgs = mgFile()
    mgData = mgs['mgFileData']
    mgFiles = mgs['mgFileFiles']
    mgStorage = mgs['mgFileStorage']
    # query = {'id':id}
    # event = mgData.find_one(query)
    finds = mgData.find( { 'location': { '$geoWithin': { '$centerSphere': [ [ 12, 1], 5 / 3963.2 ] } } }).limit(10)
    METERS_PER_MILE = 1609.34
    # finds = mgData.find({ 'location': { '$nearSphere': { '$geometry': { 'type': "Point", 'coordinates': [ 12, 1 ] }, '$maxDistance': 5 * METERS_PER_MILE } } }).limit(10)
    print(finds, dir(finds))
    return finds
