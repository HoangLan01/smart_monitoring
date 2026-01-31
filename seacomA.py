__author__ = 'osb holding jsc'
import requests
import json
import base64
from datetime import datetime, timedelta, timezone
import time
import Adafruit_DHT
import logging
import os
from logging.handlers import RotatingFileHandler
from email.message import EmailMessage
import smtplib, ssl

from app import app, db
app.app_context().push()
from app.models import scSOS, scShip, scPoint, scBox
from auth.models import Parameters
from libs.cloudCameras import mgdb

DHT_SENSOR = Adafruit_DHT.DHT22
DHT_PIN = 4 #pending

def getToken(name='astrocast_token'):
    resp = []
    if name is None:
        return resp
    try:
        item = Parameters.query.filter_by(name=str(name)).first()
        if item is not None:
            resp = str(item.value)
            return resp
    except Exception as e:
        if hasattr(e, 'message'):
            msg = e.message
        else:
            msg = str(e)
        print(msg)
    return resp

def getdeviceGuids():
    resp = []
    search = "%{}%".format('seacomA')
    boxs = scBox.query.filter(scBox.seacom_id.like(search)).order_by(scBox.id.asc()).limit(1000).all()
    for box in boxs:
        ship_id = None
        journey_id = None
        if box.gps_infor is not None:
            if box.sc_ship:
                ship_id = box.sc_ship.id
                for journey in box.sc_ship.sc_journeys:
                    if journey.enable:
                        journey_id = journey.id
            resp.append([box.id,str(box.gps_infor), ship_id, journey_id])
    print(resp)
    return(resp)

def oSeacomAMg():
    resp = {}
    try:
        collist = mgdb.list_collection_names()
        _collection = 'AstrocastMessages'
        mgAstrocastMessages = mgdb[_collection]
        if _collection not in collist:
            mgAstrocastMessages.create_index('messageGuid', unique = False)
            mgAstrocastMessages.create_index('deviceGuid', unique = False)
            mgAstrocastMessages.create_index('createdDate', unique = False)
            mgAstrocastMessages.create_index('receivedDate', unique = False)
            mgAstrocastMessages.create_index('latitude', unique = False)
            mgAstrocastMessages.create_index('longitude', unique = False)
            mgAstrocastMessages.create_index('data', unique = False)
            mgAstrocastMessages.create_index('data_decode', unique = False)
            mgAstrocastMessages.create_index('messageSize', unique = False)
            mgAstrocastMessages.create_index('callbackDeliveryStatus', unique = False)
        resp['AstrocastMessages'] = mgAstrocastMessages
    except ValueError as err:
        print(err.args)
    return resp

def mgAstrocastFind(msg):
    resp = None
    if 'messageGuid' not in msg:
        return resp
    msg = oSeacomAMg()
    mgAstrocastMessages = msg['AstroCastMessages']
    query = {}
    query['messageGuid'] = msg['messageGuid']
    event = mgAstrocastMessages.find_one(query)
    if event:
        return False
    else:
        req = mgAstrocastMessages.insert_one(msg)
        return True
days_to_subtract = 5
d = datetime.today() - timedelta(days=days_to_subtract)
url = "https://api.astrocast.com/v1/messages"

#lannh modified: define function to get temperature of device
def get_temperature():
    temperature = Adafruit_DHT.read_retry(DHT_SENSOR, DHT_PIN)
    if temperature is not None:
        return round(temperature, 1)
    else:
        return None
    
##########################################################################################
#                               lannh modified: sending email                            # 
##########################################################################################  
logfilename = '/var/log/seacom/seacomEmails.log'
not_allow_to_send = ['sonnh','toantd']
in_trial = True
logger = logging.getLogger()
logger.setLevel(logging.DEBUG)
fh = logging.FileHandler(logfilename)
formatter = logging.Formatter("%(asctime)s %(levelname)s %(message)s", "%Y-%m-%d %H:%M:%S")
fh.setFormatter(formatter)
logger.addHandler(fh)

def send_sos_email(sos):
    msg = EmailMessage()
    content = ''
    content += f'sc_sos_id: {sos.id}\r\n'
    content += f'message: SOS Alert\r\n'
    content += f'yyyymmdd: {sos.yyyymmdd}\r\n'
    content += f'hhmmss: {sos.hhmmss}\r\n'

    if sos.sc_ship:
        content += f'ship name: {sos.sc_ship.ship_name}\r\n'
        if sos.sc_ship.sc_captain:
            content += f'ship captain: {sos.sc_ship.sc_captain.full_name}\r\n'
        if sos.sc_ship.sc_shipowner:
            content += f'ship owner: {sos.sc_ship.sc_shipowner.full_name}\r\n'
    content += f'longitude: {sos.longitude}\r\n'
    content += f'latitude: {sos.latitude}\r\n'
    content += f'Show on map: https://seacomcam.com:64443/sc/folium/{sos.id}\r\n'
    content += '\r\n'

    msg.set_content(content)
    if in_trial:
        msg['Subject'] = 'SOS Alert (in trial period, for testing)!'
    else:
        msg['Subject'] = 'SOS Alert'
    msg['From'] = 'eproject@osbholding.com'

    #send to all member asscociated with the ship
    if sos.sc_ship and sos.sc_ship.sc_members:
        for member in sos.sc_ship.sc_members:
            _to = member.email
            msg['To'] = _to
            isGo = True
            for _f in not_allow_to_send:
                if _f in _to.lower():
                    print('---------------------------- not_allow_to_send {}'.format(_to))
                    isGo = False
                    break
            if isGo:
                try:
                    with smtplib.SMTP("smtp.office365.com", 587) as smtp:
                        context = ssl.create_default_context()
                        smtp.starttls(context=context)
                        smtp.login('eproject@osbholding.com','Osb!@#WSX')
                        smtp.send_message(msg)
                    print(f'Email sent to {_to}')
                    logger.info(f'Email sent to {_to}')
                except Exception as e:
                    print(f'Error sending email to {_to}: {str(e)}')
                    logger.error(f'Error sending email to {_to}: {str(e)}')

##########################################################################################
#                               end modifying                                            # 
##########################################################################################

def run():
    token = getToken()
    if token is not None:
        deviceGuids = getdeviceGuids()
        for device in deviceGuids:
            print('>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>')
            print('device: ', device)
            deviceGuid = device[1]
            ship_id = device[2]
            journey_id = device[3]
            deviceGroupGuid = None
            startReceivedDate = d.strftime('%Y/%m/%d')
            params = {}
            if deviceGuid is not None:
                params['deviceGuid'] = deviceGuid
            if deviceGroupGuid is not None:
                params['deviceGroupGuid'] = deviceGroupGuid
            params['limit'] = 10000
            params['offset'] = 0
            params['startReceivedDate'] = startReceivedDate
            payload = {}
            headers = {
                'X-Api-Key': token
            }
            response = requests.request("GET", url, headers=headers, data=payload, params=params)
            xs = json.loads(response.text)
            for x in xs:
                x['data_decode'] = base64.b64decode(x['data']).decode()
                x['status'] = 0
                if mgAstrocastFind(x):
                    if journey_id is not None:
                        if 'data_decode' in x:
                            print('add point to journey: ', journey_id)
                            msg = x['data_decode'].split(';')
                            if len(msg) == 5:
                                _point = scPoint()
                                _point.latitude = float(msg[1])
                                _point.longitude = float(msg[2])
                                _point.speed = int(float(msg[1])*1000)
                                from time import time
                                from datetime import datetime
                                from decimal import Decimal
                                ts = time()
                                utc_offset = (datetime.fromtimestamp(ts) - datetime.utcfromtimestamp(ts, tz = timezone.utc)).total_seconds()
                                date = datetime.fromtimestamp(Decimal(msg[0]) + Decimal(utc_offset))
                                yyyymmdd = date.strftime("%Y%m%d")
                                hhmmss = date.strftime("'%H%M%S")
                                _point.yyyymmdd = yyyymmdd
                                _point.hhmmss = hhmmss
                                _point.sc_journey_id = int(journey_id)

                                
                                #lannh modify: get temp from sensor
                                temperature = get_temperature()
                                if temperature is not None:
                                    _point.temperature = temperature
                                    print(f"Temperature: {temperature}°C")
                                else:
                                    print("Can not get device's temperature")
                                
                                #lannh modified: check SOS bit
                                if len(msg) > 4 and msg[4] =='1':
                                    _sos = scSOS()
                                    _sos.latitude = _point.latitude
                                    _sos.longitude = _point.longitude
                                    _sos.yyyymmdd = _point.yyyymmdd
                                    _sos.hhmmss = _point.hhmmss
                                    _sos.sc_journey_id = _point.sc_journey_id
                                    _sos.sc_ship_id = ship_id
                                    # db.session.add(_sos)
                                    # db.session.commit()
                                    # _sos.UpdateNotify()
                                    # db.session.close()
                                    # if temperature is not None:
                                    #     _sos.temperature = temperature
                                    try:
                                        db.session.add(_sos)
                                        db.session.commit()
                                        _sos.UpdateNotify()
                                        print(f"SOS alert was add for ship {ship_id} at {_point.latitude}, {_point.longitude}")
                                    except Exception as e:
                                        print(f"Error processing SOS: {str(e)}")
                                        db.session.rollback()
                                    finally:
                                        db.session.close()

                                    # try:
                                    #     db.session.add(_sos)
                                    #     print(f"SOS alert was added for ship {ship_id} at {_point.latitude}, {_point.longitude}")
                                    # except Exception as e:
                                    #     print(f"Error adding SOS alert: {str(e)}")
                                    #     db.session.rollback()
                                try:
                                    db.session.add(_point)
                                    db.session.commit()
                                except:
                                    db.session.rollback()
                        pass
                    print('----------------')
                    print(x)

if __name__ == "__main__":
    while True:
        try:
            run()
            time.sleep(120)
        except Exception as e:
            if hasattr(e, 'message'):
                msg = e.message
            else:
                msg = str(e)
            print(msg)
            logger.error(f"Error in main loop: {msg}")