import pymongo
from pymongo import ReturnDocument
import gridfs
mongodb_connect = "mongodb://113.161.141.78:64017/"  
# mongodb_connect = "mongodb://127.0.0.1:27017/" 
mgclient = pymongo.MongoClient(mongodb_connect)            
mgdb = mgclient['cloudCamera']               
collist = mgdb.list_collection_names()
print(collist)
_collection = 'oFileData'
mgFileData = mgdb[_collection]
if _collection not in collist:
    mgFileData.create_index('id', unique = False)
    mgFileData.create_index([("location", pymongo.GEOSPHERE)])
resp = {}
resp['mgFileData']= mgFileData
_collection = 'oFileStorage.files'
mgTargetFiles = mgdb[_collection]
resp['mgFileFiles']= mgTargetFiles
_collection = 'oFileStorage'
mgTargetStorage = gridfs.GridFS(mgdb, collection=_collection)
resp['mgFileStorage']= mgTargetStorage