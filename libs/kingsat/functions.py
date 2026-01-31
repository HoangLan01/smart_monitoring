__author__ = 'osb holding jsc'

import pymongo
from pymongo import ReturnDocument
from libs.kingsat import oKingsatEventGetMg, mgKingsatFind, mgGetKingsatMapping, mgGetKingsatLastLocation
from app.models import scKingsat
from sqlalchemy import or_, and_
from app import db
def sync_kingsats():
    u32_DrvIDs = []
    # database to Kingsat
    items = scKingsat.query.all()
    for item in items:
        mgs = oKingsatEventGetMg()
        mgKingsatMapping = mgs['mgKingsatMapping']
        query = {}
        query['u32_DrvID'] = item.u32_DrvID
        query['mmsi'] = item.mmsi
        print(query)
        events = mgKingsatMapping.find(query).sort([("id", pymongo.DESCENDING)]).limit(1)
        if len(list(events))>0:
            #print(len(list(events)))
            req = mgKingsatMapping.find_one_and_update(query, { '$set': 
                                                               {
                                                                "name" : item.name,
                                                                "vessel_name" : item.vessel_name,   
                                                                "imo" : item.imo,
                                                                "callsign" : item.callsign,
                                                                "acusn" : item.acusn,
                                                                "modemsn" : item.modemsn if item.modemsn is not None else 'N/A', 
                                                                "antennasn" : item.antennasn if item.antennasn is not None else 'N/A', 
                                                                "id":item.id,                                                                
                                                                } 
                                                                }, return_document = ReturnDocument.AFTER)
            # return events[0]
        else:
            print('x')
            oneEvent = {
                        "u32_DrvID" : item.u32_DrvID,
                        "name" : item.name,
                        "vessel_name" : item.vessel_name,
                        "imo" : item.imo,
                        "mmsi" : item.mmsi,
                        "callsign" : item.callsign,
                        "acusn" : item.acusn,
                        "modemsn" : item.modemsn, 
                        "antennasn" : item.antennasn, 
                        } 
            if str(item.u32_DrvID)[0:2]!='U_':
                mgKingsatMapping.insert_one(oneEvent)
            else:
                query = {}
                query['u32_DrvID'] = str(item.u32_DrvID)[2:]
                query['mmsi'] = item.mmsi
                print(query)
                req = mgKingsatMapping.find_one_and_update(query, { '$set': {"u32_DrvID" : item.u32_DrvID,}}, return_document = ReturnDocument.AFTER)
            print(oneEvent)
            pass

    # kingsat to database
    mgs = oKingsatEventGetMg()
    mgKingsatMapping = mgs['mgKingsatMapping']
    events = mgKingsatMapping.find().sort([("id", pymongo.DESCENDING)]).limit(5000)
    for event in events:
        rc = scKingsat.query.filter(and_(scKingsat.u32_DrvID == str(event['u32_DrvID']),scKingsat.mmsi==str(event['mmsi']))).order_by(scKingsat.id.desc()).first()
        if rc:
            rc.name = str(event['name'])
            rc.vessel_name = str(event['vessel_name'])
            rc.imo = str(event['imo'])
            rc.callsign = str(event['callsign'])
            rc.acusn = str(event['acusn'])
            rc.modemsn = str(event['modemsn'])
            rc.antennasn = str(event['antennasn'])
            db.session.commit()
            rc.save_entityComplex()
        else:
            n_rc = None
            n_rc = scKingsat()
            n_rc.u32_DrvID = str(event['u32_DrvID'])
            n_rc.name = str(event['name'])
            n_rc.vessel_name = str(event['vessel_name'])
            n_rc.imo = str(event['imo'])
            n_rc.callsign = str(event['callsign'])
            n_rc.mmsi = str(event['mmsi'])
            n_rc.acusn = str(event['acusn'])
            n_rc.modemsn = str(event['modemsn'])
            n_rc.antennasn = str(event['antennasn'])
            db.session.add(n_rc)
            db.session.commit()
            n_rc.save_entityComplex()
    pass
