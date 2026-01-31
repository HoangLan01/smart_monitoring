__author__ = 'osb holding jsc - exRnD team'

import json

import socket
import logging
from paho.mqtt import client as mqtt_client
import uuid
import datetime
import time
import zlib

import os
from libs.cloudCameras import MIME_types, oEventID, oEventGetMg
from libs.cloudCameras.mgFiles import mgFileSave, mgCompanyFind
from libs.kingsat.UDPmsgs import oneRecord
from libs.kingsat import oKingsatEventGetMg, mgKingsatFind, mgGetKingsatMapping, mgGetKingsatLastLocation
from libs.functions import GetDistanceAndBeaing
_basedir = None
try:
    basedir = os.path.abspath(os.path.dirname(__file__))
except:
    basedir = os.getcwd()
logfilename = os.path.join(basedir, '/var/log/seacom/seacomCleanDisk.log')
# logfilename = os.path.join(basedir, 'seacomCleanDisk.log')

logger = logging.getLogger()
logger.setLevel(logging.DEBUG)
fh = logging.FileHandler(logfilename)
formatter = logging.Formatter("%(asctime)s %(levelname)s %(message)s", "%Y-%m-%d %H:%M:%S")
fh.setFormatter(formatter)
logger.addHandler(fh)
cleanConfig = {
    'longestDays': 45,
    'pertime': 5000
}

import pymongo
from pymongo import ReturnDocument
from bson import ObjectId
mgs = oEventGetMg()
def run():
    pass
    logging.info('Starting')
    print('Starting')
    while True:
        try:
            logging.info('re-rescan')
            print('re-rescan')
            mgEventMetaData = mgs['mgEventMetaData']
            query = {}
            # 
            _timestamp = datetime.datetime.now().timestamp()-3600*24*cleanConfig['longestDays']
            _str_lt = datetime.datetime.utcfromtimestamp(_timestamp).strftime("%Y%m%dT%H%M%S.%fZ")
            query['internal_date'] = {"$lt": _str_lt}
            # query['gnss_date'] = {"$lt": datetime.datetime.now().timestamp()-3600*24*cleanConfig['longestDays']}
            events = mgEventMetaData.find(query).sort([("id", pymongo.ASCENDING)]).limit(cleanConfig['pertime'])
            i=0
            for event in events:
                i+=1
                _id_event = event['_id']
                event_id = event['id']
                # print(event)
                # break
                mgEventMetaData.delete_one({"_id" : _id_event})
                print('[ ] delete Metadata', i, event_id)
                logging.info('[ ] delete Metadata. eventid = {}'.format(event_id))
                mgData = mgs['mgFileData']
                mgStorage = mgs['mgFileStorage']
                query = {'id':event_id}
                eventAttachedFile = mgData.find_one(query)
                if eventAttachedFile:
                    _id_data = eventAttachedFile['_id']
                    mgData.delete_one({"_id" : _id_data})
                    print('[x] delete file data', i, event_id)
                    logging.info('[x] delete file data. eventid = {}'.format(event_id))
                    _id_file = eventAttachedFile['inserted_id']
                    grid_fs_file = mgStorage.find_one({'_id': ObjectId(_id_file)})
                    if grid_fs_file:
                        mgStorage.delete(ObjectId(_id_file))
                        print('[x] delete file content', i, event_id)
                        logging.info('[x] delete file content. eventid = {}'.format(event_id))
            
        except Exception as e:
            if hasattr(e, 'message'):
                t_msg = str(e.message)
            else:
                t_msg = str(e)
            print('error', t_msg)
            logging.info(t_msg)
        sleepTime = 5
        print('sleepTime {}'.format(sleepTime))
        logging.info('sleepTime {}'.format(sleepTime))
        time.sleep(sleepTime)

if __name__ == '__main__':
    run()