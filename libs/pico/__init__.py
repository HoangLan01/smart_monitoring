__author__ = 'osb holding jsc'
import pymongo
import gridfs
import json
from datetime import datetime

from libs.cloudCameras import mgdb, cfg, _max_items_per_collection, oInforID
mcu_config = {
    'seacom_id': 'PICO_SEACOM_001',
    "name" : "osb_KySon", 
    "vessel_name" : "osb_Kyson", 
	"reg_number" : "N/A", 
    "acusn" : "N/A", 
    "imo" : "1100000", 
	"mmsi" : "110000001", 
    "callsign" : "N/A", 
    "modemsn" : "N/A", 
    "antennasn" : "N/A",
	'waiting': 10
}


def oPicoEventGetMg(id = 0):
    resp = {}
    id = int(id)
    try:
        collist = mgdb.list_collection_names()
        _index = str(int(int(id) / _max_items_per_collection))
        _collection = 'PicoEventMetaData_'+str(_index)
        mgEventMetaData = mgdb[_collection]
        if _collection not in collist:
            # mgEventMetaData.create_index([("src", pymongo.TEXT)])
            mgEventMetaData.create_index('id', unique = False)
            mgEventMetaData.create_index('seacom_id', unique = False)
            mgEventMetaData.create_index('name', unique = False)
            mgEventMetaData.create_index('vessel_name', unique = False)
            mgEventMetaData.create_index('reg_number', unique = False)
            mgEventMetaData.create_index('acusn', unique = False)
            mgEventMetaData.create_index('imo', unique = False)
            mgEventMetaData.create_index('mmsi', unique = False)
            mgEventMetaData.create_index('callsign', unique = False)
            mgEventMetaData.create_index('modemsn', unique = False)
            mgEventMetaData.create_index('antennasn', unique = False)
            mgEventMetaData.create_index('u32_UTCtimestamp', unique = False)
            mgEventMetaData.create_index('timestamp', unique = False)
            mgEventMetaData.create_index([("location", pymongo.GEOSPHERE)])
            mgEventMetaData.create_index('lon', unique = False)
            mgEventMetaData.create_index('lat', unique = False)
            mgEventMetaData.create_index('sos', unique = False)
        resp['mgPicoEventMetaData']= mgEventMetaData
        
        # u32_DrvID, s32_modemsn
        _collection = 'PicoInformations'
        mgPicoInformation = mgdb[_collection]
        if _collection not in collist:
            # mgEventMetaData.create_index([("src", pymongo.TEXT)])
            mgPicoInformation.create_index('id', unique = False)
            mgPicoInformation.create_index('seacom_id', unique = False)
            mgPicoInformation.create_index('name', unique = False)
            mgPicoInformation.create_index('vessel_name', unique = False)
        resp['mgPicoInformations']= mgPicoInformation
        
    except ValueError as err:
        print(err.args)
    # dict_keys(['mgEventMetaData', 'mgFileData', 'mgFileFiles', 'mgFileStorage', 'mgCompany'])
    return resp


def mgPicoFind(seacom_id=None, name=None, vessel_name = None):
    resp = None
    if seacom_id is None or name is None:
        return resp
    mgs = oPicoEventGetMg()
    mgPicoInformations = mgs['mgPicoInformations']
    query = {}
    if seacom_id is not None:
        query['seacom_id'] = seacom_id
    if name is not None:
        query['name'] = name
    if vessel_name is not None:
        query['vessel_name'] = vessel_name

    event = mgPicoInformations.find_one(query)
    if event:
        return event
    else:
        query['id'] = oInforID()
        req = mgPicoInformations.insert_one(query)
        event = mgPicoInformations.find_one(query)
        return event

def mgPicoInformations():
    resp = {}
    # mgs = oPicoEventGetMg()
    mgCompany = mgdb['PicoInformations']
    # .sort([("field1", pymongo.ASCENDING), ("field2", pymongo.DESCENDING)])
    items = mgCompany.find().sort([("seacom_id", pymongo.ASCENDING)]).limit(1000)
    for item in items:
        if 'seacom_id' in item:
            if item['seacom_id'] not in resp:
                resp[item['seacom_id']] = []
            if 'vessel_name' in item:
                if item['vessel_name'] not in resp[item['seacom_id']] :
                    resp[item['seacom_id']].append(item['vessel_name'])
        # print(item)
    return resp

def mgGetPicoLastLocation(seacom_id=None):
    resp = None
    if seacom_id is None:
        return resp
    mgs = oPicoEventGetMg()
    mgPicoEventMetaData = mgs['mgPicoEventMetaData']
    query = {}
    if seacom_id is not None:
        query['seacom_id'] = seacom_id
    gnss_date = datetime.now().timestamp()
    # query['u32_UTCtimestamp'] = {"$lt": gnss_date - 600}
    events = mgPicoEventMetaData.find(query).sort([("u32_UTCtimestamp", pymongo.DESCENDING)]).limit(1)
    if events:
        print(events)
        return events[0]
    else:
        return resp