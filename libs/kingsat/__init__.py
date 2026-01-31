__author__ = 'osb holding jsc'
import pymongo
import gridfs
import json
from datetime import datetime

from libs.cloudCameras import mgdb, cfg, _max_items_per_collection, oInforID


def oKingsatEventGetMg(id = 0):
    resp = {}
    id = int(id)
    try:
        collist = mgdb.list_collection_names()
        _index = str(int(int(id) / _max_items_per_collection))
        _collection = 'KingsatEventMetaData_'+str(_index)
        mgEventMetaData = mgdb[_collection]
        if _collection not in collist:
            # mgEventMetaData.create_index([("src", pymongo.TEXT)])
            mgEventMetaData.create_index('id', unique = False)
            mgEventMetaData.create_index('u32_DrvID', unique = False)
            mgEventMetaData.create_index('u32_UTCtimestamp', unique = False)
            mgEventMetaData.create_index('s32_modemsn', unique = False)
            mgEventMetaData.create_index([("location", pymongo.GEOSPHERE)])
            mgEventMetaData.create_index('lon', unique = False)
            mgEventMetaData.create_index('lat', unique = False)
            
        resp['mgKingsatEventMetaData']= mgEventMetaData
        
        # u32_DrvID, s32_modemsn
        _collection = 'KingsatInformations'
        mgKingsatInformation = mgdb[_collection]
        if _collection not in collist:
            # mgEventMetaData.create_index([("src", pymongo.TEXT)])
            mgKingsatInformation.create_index('id', unique = False)
            mgKingsatInformation.create_index('u32_DrvID', unique = False)
            mgKingsatInformation.create_index('s32_modemsn', unique = False)
        resp['mgKingsatInformations']= mgKingsatInformation
        
        _collection = 'KingsatMapping'
        mgKingsatMapping = mgdb[_collection]
        if _collection not in collist:
            # mgEventMetaData.create_index([("src", pymongo.TEXT)])
            mgKingsatMapping.create_index('id', unique = False)
            mgKingsatMapping.create_index('u32_DrvID', unique = False)
            mgKingsatMapping.create_index('name', unique = False)
            mgKingsatMapping.create_index('imo', unique = False)
            mgKingsatMapping.create_index('mmsi', unique = False)
            mgKingsatMapping.create_index('acusn', unique = False)
            mgKingsatMapping.create_index('modemsn', unique = False)
            mgKingsatMapping.create_index('antennasn', unique = False)
        resp['mgKingsatMapping']= mgKingsatMapping
    except ValueError as err:
        print(err.args)
    # dict_keys(['mgEventMetaData', 'mgFileData', 'mgFileFiles', 'mgFileStorage', 'mgCompany'])
    return resp


def mgKingsatFind(u32_DrvID=None, s32_modemsn=None):
    resp = None
    if u32_DrvID is None or s32_modemsn is None:
        return resp
    mgs = oKingsatEventGetMg()
    mgKingsatInformations = mgs['mgKingsatInformations']
    query = {}
    if u32_DrvID is not None:
        query['u32_DrvID'] = u32_DrvID
    if s32_modemsn is not None:
        query['s32_modemsn'] = s32_modemsn

    event = mgKingsatInformations.find_one(query)
    if event:
        return event
    else:
        query['id'] = oInforID()
        req = mgKingsatInformations.insert_one(query)
        event = mgKingsatInformations.find_one(query)
        return event

def mgKingsatInformations():
    resp = {}
    # mgs = oKingsatEventGetMg()
    mgCompany = mgdb['KingsatInformations']
    # .sort([("field1", pymongo.ASCENDING), ("field2", pymongo.DESCENDING)])
    items = mgCompany.find().sort([("u32_DrvID", pymongo.ASCENDING)]).limit(1000)
    for item in items:
        if 'u32_DrvID' in item:
            if item['u32_DrvID'] not in resp:
                resp[item['u32_DrvID']] = []
            if 's32_modemsn' in item:
                if item['s32_modemsn'] not in resp[item['u32_DrvID']] :
                    resp[item['u32_DrvID']].append(item['s32_modemsn'])
        # print(item)
    return resp

def mgGetKingsatInfors(u32_DrvID=None, s32_modemsn=None):
    per_page = 20
    offset = 0
    resp = {}
    KingsatInformations = mgKingsatInformations()
    {'x': {'x': ['haha']}, 'vietthuan': {574004330: ['gnss', 'cam2', 'cam1']}}
    del_keys = []
    if u32_DrvID is not None:
        keys = KingsatInformations.keys()
        for key in keys:
            if key != u32_DrvID:
                del_keys.append(key)
    print(KingsatInformations)
    for _del in del_keys:
        del KingsatInformations[_del]
    del_keys = []
    params = []
    print(KingsatInformations)
    for _u32_DrvID, key in KingsatInformations.items():
        params.append(_u32_DrvID)
    print(params)
    mgs = oKingsatEventGetMg()
    mgEventMetaData = mgs['mgKingsatEventMetaData']
    for item in params:
        
        query = {}
        query['u32_DrvID'] = item
        print('query',query)
        events = mgEventMetaData.find(query).sort([("u32_UTCtimestamp", pymongo.DESCENDING)]).skip(offset).limit(per_page)
        _item = []
        for event in events:
            _params = {}
            for key, value in event.items():
                _params[key] = value
            _params['fulltext'] = str(json.dumps(params, sort_keys=True, indent=4))
            _item.append(_params)
        resp[item] = _item
    return resp

def mgGetKingsatMapping(u32_DrvID=None):
    resp = None
    if u32_DrvID is None:
        return resp
    mgs = oKingsatEventGetMg()
    mgKingsatMapping = mgs['mgKingsatMapping']
    query = {}
    if u32_DrvID is not None:
        query['u32_DrvID'] = u32_DrvID
    events = mgKingsatMapping.find(query).sort([("id", pymongo.DESCENDING)]).limit(1)
    if events:
        return events[0]
    else:
        return resp

def mgGetKingsatLastLocation(u32_DrvID=None):
    resp = None
    if u32_DrvID is None:
        return resp
    mgs = oKingsatEventGetMg()
    mgKingsatEventMetaData = mgs['mgKingsatEventMetaData']
    query = {}
    if u32_DrvID is not None:
        query['u32_DrvID'] = u32_DrvID
    gnss_date = datetime.now().timestamp()
    query['u32_UTCtimestamp'] = {"$lt": gnss_date - 600}
    events = mgKingsatEventMetaData.find(query).sort([("u32_UTCtimestamp", pymongo.DESCENDING)]).limit(1)
    if events:
        return events[0]
    else:
        return resp
