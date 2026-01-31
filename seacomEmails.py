__author__ = 'osb holding jsc'
import json

import socket
import logging
import datetime

import os
import time

import smtplib, ssl
from email.message import EmailMessage
from flask import jsonify, url_for

_basedir = None
try:
    basedir = os.path.abspath(os.path.dirname(__file__))
except:
    basedir = os.getcwd()
# logfilename = os.path.join(basedir, 'seacomEmails.log')
logfilename = '/var/log/seacom/seacomEmails.log'
not_allow_to_send = ['sonnh', 'toantd']
in_trial = True

logger = logging.getLogger()
logger.setLevel(logging.DEBUG)
fh = logging.FileHandler(logfilename)
formatter = logging.Formatter("%(asctime)s %(levelname)s %(message)s", "%Y-%m-%d %H:%M:%S")
fh.setFormatter(formatter)
from app import app, db
from app.models import scSosNotify
app.app_context().push()
def run():
    pass
    logging.info('Starting')
    print('Starting')
    while True:
        logging.info('re-rescan')
        print('re-rescan')
        msgSOSs = scSosNotify.query.filter_by(enable=True).order_by(scSosNotify.id.asc()).limit(100).all()
        for msgSOS in msgSOSs:
            msg = EmailMessage()
            content = ''
            content += '{}: {}\r\n'.format('sc_sos_id', msgSOS.sc_sos_id)
            content += '{}: {}\r\n'.format('message', msgSOS.message)
            content += '{}: {}\r\n'.format('yyyymmdd', msgSOS.yyyymmdd)
            content += '{}: {}\r\n'.format('hhmmss', msgSOS.hhmmss)
            if msgSOS.sc_sos:
                if msgSOS.sc_sos.scmember:
                    content += '{}: {}\r\n'.format('from seacom member', str(msgSOS.sc_sos.scmember.id)+'. '+msgSOS.sc_sos.scmember.fullname +' ({})'.format(msgSOS.sc_sos.scmember.username))
                content += '{}: {}\r\n'.format('ship name', msgSOS.sc_sos.sc_ship.ship_name)
                content += '{}: {}\r\n'.format('ship captain', msgSOS.sc_sos.sc_ship.sc_captain.full_name)
                content += '{}: {}\r\n'.format('ship owner', msgSOS.sc_sos.sc_ship.sc_shipowner.full_name)
                if msgSOS.sc_sos.sc_point:
                      content += '{}: {}\r\n'.format('longitude', msgSOS.sc_sos.sc_point.longitude)
                      content += '{}: {}\r\n'.format('latitude', msgSOS.sc_sos.sc_point.latitude)
                      content += '{}: {}\r\n'.format('Show on map',  'https://seacomcam.com:64443/sc/folium/{}'.format(msgSOS.sc_sos.sc_point.id))
            content += '\r\n'
            msg.set_content(content)
            if in_trial:
                print( str(msgSOS.message) + ' (in trail period, for testing)!')
                msg['Subject'] = str(msgSOS.message) + ' (in trail period, for testing)!'
            else:
                msg['Subject'] = msgSOS.message
            msg['From'] = 'eproject@osbholding.com'
            _to = msgSOS.scmember.email
            msg['To'] =_to
            isGo = True
            for _f in not_allow_to_send:
                _to = str(_to)
                if _to.find(_f)>-1:
                    print('---------------------------- not_allow_to_send {}'.format(_to))
                    isGo = False
            with smtplib.SMTP("smtp.office365.com", 587) as smtp:
                context = ssl.create_default_context() 
                smtp.starttls(context=context)
                smtp.login('eproject@osbholding.com', 'Osb!@#WSX')
                if isGo:
                    smtp.send_message(msg)
                print('Email sent to {}'.format(_to))
                logging.info('Email sent to {}'.format(_to))
            msgSOS.enable = False
            db.session.commit()
            pass
        try:
            pass
        except Exception as e:
            db.session.rollback()
            try:
                app.app_context().push()
            except:
                pass
            # print(msgBuff.payload)
            if hasattr(e, 'message'):
                t_msg = str(e.message)
            else:
                t_msg = str(e)
            print('error', t_msg)
            logging.info(t_msg)
        time.sleep(15)
if __name__ == '__main__':
    run()