__author__ = 'osb holding jsc'
# Tango models
from decimal import Decimal
from email import message
import imp
# from itsdangerous import URLSafeTimedSerializer as Serializer
from itsdangerous import TimedJSONWebSignatureSerializer as Serializer
from app import app, db
from datetime import datetime
from time import time
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import UserMixin, AnonymousUserMixin
from hashlib import md5
from flask_login import current_user
import jwt
import os
import json
from flask_avatars import Identicon
from flask import url_for
# from app.routes import index
from sqlalchemy import DateTime, and_, or_
from sqlalchemy.dialects.postgresql import BIGINT, FLOAT, DOUBLE_PRECISION, ARRAY, TEXT

from auth.models import User, Department

class emp_event (db.Model):
    __tablename__ = 'emp_events'
    id = db.Column(db.Integer, primary_key=True)
    emp_id = db.Column(db.Integer, db.ForeignKey('users.id'),index=True, nullable=True)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    event_time = db.Column(db.Numeric(20,2), default = 0)
    timezone = db.Column(db.Integer, default = 7)
    yyyy = db.Column(db.String(4), default = '0000')
    mm = db.Column(db.String(4), default = '00')
    dd = db.Column(db.String(4), default = '00')
    hh = db.Column(db.String(4), default = '00')
    mo = db.Column(db.String(4), default = '00')
    ss = db.Column(db.String(4), default = '00')
    type = db.Column(db.String(80), default = 'UNKOWN')
    device = db.Column(db.String(20), default = 'UNKOWN')
    ipaddess = db.Column(db.String(80), default = 'UNKOWN')

    def __repr__(self):
        return '<emp_event {}>'.format(self.emp_id)
    
    def __init__(self, emp_id, event_time = None,**kwargs):
        if event_time is None:
            event_time = datetime.utcnow().timestamp()
        ts = time()
        utc_offset = (datetime.fromtimestamp(ts) - datetime.utcfromtimestamp(ts)).total_seconds()
        self.emp_id = None if not emp_id else int(emp_id)
        self.event_time = Decimal(event_time)
        date = datetime.fromtimestamp(float(self.event_time)+utc_offset)
        self.yyyy = date.strftime("%Y")
        self.mm = date.strftime("%m")
        self.dd = date.strftime("%d")
        self.hh = date.strftime("%H")
        self.mo = date.strftime("%I")
        self.ss = date.strftime("%S")

# from sqlalchemy import or_, and_    

class emp_record (db.Model):
    __tablename__ = 'emp_records'
    id = db.Column(db.Integer, primary_key=True)
    emp_id = db.Column(db.Integer, db.ForeignKey('users.id'),index=True)
    emp_id_index = db.Column(db.String(80), default = '0.00000000', index=True)
    yyyy = db.Column(db.String(4), default = '0000')
    mm = db.Column(db.String(4), default = '00')
    dd = db.Column(db.String(4), default = '00')
    event_start = db.Column(db.Numeric(20,2), default = 0)
    event_length = db.Column(db.Integer, default = 0)
    event_count = db.Column(db.Integer, default = 0)
    latest_event_time = db.Column(db.Numeric(20,2), default = 0, index=True)
    status = db.Column(db.String(80), default = 'UNKOWN')
    # add field image
    latest_image = db.Column(db.String(200), default='')
    def __repr__(self):
        return '<emp_record {}>'.format(self.emp_id)

    def __init__(self, emp_id, event_time = None, latest_image='', set_status = 'UNKOWN', **kwargs):
        self.latest_image = latest_image
        if event_time is None:
            event_time = datetime.utcnow().timestamp()
        self.emp_id = int(emp_id)
        ts = time()
        utc_offset = (datetime.fromtimestamp(ts) - datetime.utcfromtimestamp(ts)).total_seconds()
        date = datetime.fromtimestamp(Decimal(event_time)+Decimal(utc_offset))
        emp_id_index = str(int(emp_id))+'.'+date.strftime("%Y%m%d")
        record = db.session.query(emp_record).filter(emp_record.emp_id_index==emp_id_index).first()        
        if record is not None:
            # print('update emp_record')
            if Decimal(event_time)> record.latest_event_time:
                self.latest_event_time = Decimal(event_time)
                if record.status !='OUT':
                    # self.event_length = int(record.event_length+Decimal(event_time)-record.latest_event_time)
                    print(Decimal(event_time), ' - ', record.event_start)
                    self.event_length = Decimal(event_time) - record.event_start
                    print('= ', self.event_length)
                self.event_count = record.event_count+1
                if set_status != 'UNKOWN':
                    self.status = set_status
                if record.status =='OUT' and set_status == 'UNKOWN':
                    self.status = 'IN'
                    pass
            else:
                print('not update emp_record')
                pass
            # self.status = set_status
        else:
            # print('new emp_record')
            self.emp_id = int(emp_id)
            self.yyyy = date.strftime("%Y")
            self.mm = date.strftime("%m")
            self.dd = date.strftime("%d")
            self.event_start = Decimal(event_time)
            self.emp_id_index = str(self.emp_id)+'.'+self.yyyy+self.mm+self.dd
            self.event_length = 0
            self.latest_event_time = Decimal(event_time)
            self.event_count =1
            self.status = 'IN'
            pass
    
    def punchInOut(self, emp_id, event_time = None, set_status = 'UNKOWN', **kwargs):
        if event_time is None:
            event_time = datetime.utcnow().timestamp()
        self.emp_id = int(emp_id)
        ts = time()
        utc_offset = (datetime.fromtimestamp(ts) - datetime.utcfromtimestamp(ts)).total_seconds()
        date = datetime.fromtimestamp(Decimal(event_time)+Decimal(utc_offset))
        emp_id_index = str(int(emp_id))+'.'+date.strftime("%Y%m%d")
        record = db.session.query(emp_record).filter(emp_record.emp_id_index==emp_id_index).first()        
        if record is not None:
            # print('update emp_record')
            if Decimal(event_time)> record.latest_event_time:
                print('>>>>>>>>>>>>>>>>>>>>>>> PING', Decimal(event_time))
                if record.status !='OUT':
                    # self.event_length = int(record.event_length+Decimal(event_time)-record.latest_event_time)
                    self.event_length = int(Decimal(event_time) - record.event_start)
                    print('update event_length: '+str(self.event_length))
                self.event_count = record.event_count+1
                self.latest_event_time = Decimal(event_time)
                print('ping', event_time)
                if set_status != 'UNKOWN':
                    self.status = set_status
                if record.status =='OUT' and set_status == 'UNKOWN':
                    # self.status = 'IN'
                    pass
            else:
                print('xxxxxxxxxxxxxxx PunchInOut',emp_id_index,'  ',event_time, '  ',record.latest_event_time )
                print('_____',(int(record.latest_event_time) - int(event_time))/60)
                pass
            # self.status = set_status
        pass

    def getStatus(self, emp_id=None, yyyymmdd = None, set_status = 'UNKOWN', **kwargs):
        if emp_id is None:
            emp_id = int(self.emp_id)
        if yyyymmdd is None:
            event_time = datetime.utcnow().timestamp()
            ts = time()
            utc_offset = (datetime.fromtimestamp(ts) - datetime.utcfromtimestamp(ts)).total_seconds()
            date = datetime.fromtimestamp(Decimal(event_time)+Decimal(utc_offset))
            yyyymmdd = date.strftime("%Y%m%d")
            pass
        pass
        emp_id_index = str(int(emp_id))+'.'+yyyymmdd
        record = db.session.query(emp_record).filter(emp_record.emp_id_index==emp_id_index).first()
        # print(event_time)
        
        if record is not None:
            return record.status
            pass    
        else:
            return ''
            pass
    
    def getProgress(self, emp_id=None, yyyymmdd = None, set_status = 'UNKOWN', **kwargs):
        if emp_id is None:
            emp_id = int(self.emp_id)
        if yyyymmdd is None:
            event_time = datetime.utcnow().timestamp()
            ts = time()
            utc_offset = (datetime.fromtimestamp(ts) - datetime.utcfromtimestamp(ts)).total_seconds()
            date = datetime.fromtimestamp(Decimal(event_time)+Decimal(utc_offset))
            yyyymmdd = date.strftime("%Y%m%d")
            pass
        pass
        emp_id_index = str(int(emp_id))+'.'+yyyymmdd
        record = db.session.query(emp_record).filter(emp_record.emp_id_index==emp_id_index).first()
        # print(event_time)
        
        if record is not None:
            workday = 8*60*60
            duration = record.event_length
            if duration > workday:
                duration = workday
            return int(duration*100/workday)
            pass    
        else:
            return 0
            pass

class face_encoding128(db.Model):
    __tablename__ = 'face_encoding128s'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), default=None, index=True)
    visitor_id = db.Column(db.Integer, db.ForeignKey('emp_visitors.id'), default=None, index=True)
    encoding128 = db.Column(db.String(4000), index=True)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    latest_update_time = db.Column(db.Numeric(20,2), default=0)
    # emp_events = db.relationship('emp_event', backref='face_encoding128', lazy='dynamic')


    def __repr__(self):
        return '<face_encoding128 {}>'.format(self.id)

class OTT_Notify(db.Model):
    __tablename__ = 'OTT_Notifies'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    timestamp = db.Column(db.Numeric(20,2), index=True, default=time)
    type = db.Column(db.String(140), default='IN')
    body = db.Column(db.String(4096), default='')
    sent = db.Column(db.Boolean, default=False, index=True)
    sent_to = db.Column(db.String(140))
    sent_time = db.Column(db.Numeric(20,2), default=0)

    def __repr__(self):
        return '<OTT_Notifies {}>'.format(self.user_id)
    # def get_data(self):
        # return json.loads(str(self.payload_json))

class emp_train(db.Model):
    __tablename__ = 'emp_trains'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(140), index=True)
    trained = db.Column(db.Boolean, default=False, index=True)
    in_progress = db.Column(db.Boolean, default=False, index=True)

class emp_visitor(db.Model):
    __tablename__ = 'emp_visitors'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(140), index=True)
    company = db.Column(db.String(140), default='', index=True)
    id_card = db.Column(db.String(200))
    phone = db.Column(db.String(25))
    vip = db.Column(db.Boolean(), default=False, index=True)
    emp_visitor_events = db.relationship('emp_visitor_event', backref='visitor', lazy='dynamic')



class emp_visitor_event(db.Model):
    __tablename__ = 'emp_visitor_events'
    id = db.Column(db.Integer, primary_key=True)
    emp_visitor_id = db.Column(db.Integer, db.ForeignKey('emp_visitors.id'), default=None, index=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), default=None, index=True)
    timestamp = db.Column(db.Numeric(20,2), index=True, default=time)
    content = db.Column(db.String(1000))
    note = db.Column(db.String(1000))
    start_time = db.Column(db.String(20), index=True, default=time)
    end_time = db.Column(db.String(20), index=True, default=time)

class emp_visitor_auto(db.Model):
    __tablename__ = 'emp_visitor_autos'
    id = db.Column(db.Integer, primary_key=True)
    emp_visitor_id = db.Column(db.Integer, db.ForeignKey('emp_visitors.id'), default=None, index=True)
    yyyy = db.Column(db.String(4), default='0000')
    mm = db.Column(db.String(4), default='00')
    dd = db.Column(db.String(4), default='00')

# ----------------------------------------------------------------------------------------------------|
# -------------------------------------- seacom model ------------------------------------------------+
# ----------------------------------------------------------------------------------------------------|
class scEntityComplex(db.Model):
    __tablename__ = 'sc_entity_complexs'
    id                  = db.Column(db.Integer, primary_key=True, index=True)
    collection          = db.Column(db.String(50), index=True)
    link                = db.Column(db.String(1024), index=True)
    entityComplex       = db.Column(db.String(10000), index=True, default = None, nullable=True)
    s_entityComplex     = db.Column(db.String(10000))

    @staticmethod
    def update(collection, link, entityComplex, s_entityComplex):
        rc = scEntityComplex.query.filter_by(link =link).first()
        if rc:
            rc.collection = collection
            rc.entityComplex = entityComplex
            rc.s_entityComplex = s_entityComplex
            try:
                db.session.commit()
                return True
            except:
                db.session.rollback()
                return False
        else:
            new_rc = scEntityComplex()
            new_rc.collection = collection
            new_rc.link = link
            new_rc.entityComplex = entityComplex
            new_rc.s_entityComplex = s_entityComplex
            try:
                db.session.add(new_rc)
                db.session.commit()
                return True
            except:
                db.session.rollback()
                return False

class scDomain(db.Model):
    __tablename__ = 'sc_domains'
    id = db.Column(db.Integer, primary_key=True, index=True)
    name = db.Column(db.String(50))
    sc_domain_items = db.relationship('scDomainItem', backref='sc_domain', lazy='dynamic')
    @staticmethod
    def init():
        domains = ['task_status', 'action_type', 'contract_status']
        if scDomain.query.count() == 0:
            for domain in domains:
                new_domain = scDomain(name=domain)
                try:
                    db.session.add(new_domain)
                    db.session.commit()
                except Exception as ex:
                    db.session.rollback()
                    app.logger.info(ex)
            pass

    @staticmethod
    def get_domain_id(domain_name):
        return scDomain.query.filter_by(name=domain_name).limit(1).first().id

    @staticmethod
    def get_domains(domain_name):
        domain = scDomain.query.filter_by(name=domain_name).limit(1).first()
        if domain is None:
            return []
        return [(domain_item.id, domain_item.name) for domain_item in domain.sc_domain_items.all()]
    
    @staticmethod
    def get_domains_items(domain_name):
        resp = {}
        domain = scDomain.query.filter_by(name=domain_name).limit(1).first()
        items = domain.sc_domain_items.all()
        for item in items:
            resp[item.name] = item
        return resp

class scDomainItem(db.Model):
    __tablename__ = 'sc_domain_items'
    id = db.Column(db.Integer, primary_key=True, index=True)
    name = db.Column(db.String(50))
    sc_domain_id = db.Column(db.Integer, db.ForeignKey('sc_domains.id'))
    sc_icon_id =  db.Column(db.Integer, db.ForeignKey('sc_icons.id'))
    sc_actions=  db.relationship('scAction', backref='sc_actions', lazy='dynamic')
    sc_tasks=  db.relationship('scTask', backref='sc_task_status', lazy='dynamic')
    sc_topics=  db.relationship('scTopic', backref='sc_topic_status', lazy='dynamic')
    sc_comments=  db.relationship('scComment', backref='sc_diary', lazy='dynamic')

    


class scCategory(db.Model):
    __tablename__ = 'sc_categories'
    id = db.Column(db.Integer, primary_key=True, index=True)
    name = db.Column(db.String(50))
    sc_sub_categories = db.relationship('scSubCategory', backref='sc_category', lazy='dynamic')

    @staticmethod
    def get_sub_categories(category_name):
        category = scCategory.query.filter_by(name=category_name).limit(1).first()
        if category is None:
            return []
        return [(category_item.id, category_item.name) for category_item in category.sc_sub_categories.all()]

class scSubCategory(db.Model):
    __tablename__ = 'sc_sub_categories'
    id = db.Column(db.Integer, primary_key=True, index=True)
    name = db.Column(db.String(50))
    sc_category_id = db.Column(db.Integer, db.ForeignKey('sc_categories.id'))
    sc_icon_id = db.Column(db.Integer, db.ForeignKey('sc_icons.id'))

    sc_infs = db.relationship('scInf', backref='sc_sub_category', lazy='dynamic')

    @staticmethod
    def get_name_by_id(sub_category_id):
        return scSubCategory.query.filter_by(id=sub_category_id).limit(1).first().name

class scTask(db.Model):
    __tablename__ = 'sc_tasks'
    id = db.Column(db.Integer, primary_key=True, index=True)
    start_date = db.Column(db.DateTime)
    end_date = db.Column(db.DateTime)
    title = db.Column(db.String(200))
    content = db.Column(db.String(2000), default='')
    assignee = db.Column(db.String(200), default='')
    sc_inf_id = db.Column(db.Integer, db.ForeignKey('sc_infs.id'))
    task_status = db.Column(db.Integer, db.ForeignKey('sc_domain_items.id'))
    sc_photos = db.relationship('scPhoto', backref='sc_task', lazy='dynamic')
    scTopicID = db.Column(db.Integer, db.ForeignKey('sc_topics.id'), index=True)

class scAction(db.Model):
    __tablename__ = 'sc_actions'
    id = db.Column(db.Integer, primary_key=True, index=True)
    action_date = db.Column(db.DateTime)
    action_type = db.Column(db.Integer, db.ForeignKey('sc_domain_items.id'))
    title = db.Column(db.String(200))
    content = db.Column(db.String(2000), default='')
    sc_inf_id = db.Column(db.Integer, db.ForeignKey('sc_infs.id'))
    sc_photos = db.relationship('scPhoto', backref='sc_action', lazy='dynamic')
    scTopicID = db.Column(db.Integer, db.ForeignKey('sc_topics.id'), index=True)

class scUnitBiz(db.Model):
    __tablename__ = 'sc_unit_bizs'
    id = db.Column(db.Integer, primary_key=True, index=True)
    name = db.Column(db.String(50), nullable=False)

class scUnitTec(db.Model):
    __tablename__ = 'sc_unit_tecs'
    id = db.Column(db.Integer, primary_key=True, index=True)
    name = db.Column(db.String(50), nullable=False)

class scExternalUnit(db.Model):
    __tablename__ = 'sc_external_units'
    id = db.Column(db.Integer, primary_key=True, index=True)
    name = db.Column(db.String(50), nullable=False)
    sc_contacts = db.relationship('scContact', backref='sc_external_unit', lazy='dynamic')
    sc_contracts = db.relationship('scContract', backref='sc_external_unit', lazy='dynamic')

class scEquipment(db.Model):
    __tablename__ = 'sc_equipments'
    id = db.Column(db.Integer, primary_key=True, index=True)
    name = db.Column(db.String(100), unique=True)
    code = db.Column(db.String(20), unique=True)
    sc_sub_category_id = db.Column(db.Integer, db.ForeignKey('sc_sub_categories.id'))
    sc_vendor_id = db.Column(db.Integer, db.ForeignKey('sc_vendors.id'))
    sc_equipment_infs = db.relationship('scEquipmentInf', backref='sc_equipment', lazy='dynamic')
    @staticmethod
    def get_infs(name="map_nas"):
        category = scCategory.query.filter_by(name=name).limit(1).first()
        if category is None:
            return []
        category_id = category.id
        return [(sub_category.id, sub_category.name) for sub_category in scCategory.query.filter_by(map_category_id=category_id).all()]

    @staticmethod
    def get_equipments():
        category = scCategory.query.filter_by(name='map_ne').limit(1).first()
        if category is None:
            return []
        category_id = category.id
        return [(sub_category.id, sub_category.name) for sub_category in scCategory.query.filter_by(map_category_id=category_id).all()]

    @staticmethod
    def get_name_by_id(sub_category_id):
        return scSubCategory.query.filter_by(id=sub_category_id).limit(1).first().name


class scEquipmentInf(db.Model):
    __tablename__ = 'sc_equipment_infs'
    id = db.Column(db.Integer, primary_key=True, index=True)
    sc_equipment_id = db.Column(db.Integer, db.ForeignKey('sc_equipments.id'))
    sc_inf_id = db.Column(db.Integer, db.ForeignKey('sc_infs.id'))
    amount = db.Column(db.Integer, default=0)

class scInf(db.Model):
    __tablename__ = 'sc_infs'
    id = db.Column(db.Integer, primary_key=True, index=True)
    name = db.Column(db.String(50))
    code = db.Column(db.String(50), unique=True)
    inf_type = db.Column(db.String(50))

    sc_sub_category_id = db.Column(db.Integer, db.ForeignKey('sc_sub_categories.id'), default=6)
    sc_location_id = db.Column(db.Integer, db.ForeignKey('sc_locations.id'))
    sc_unit_biz_id = db.Column(db.Integer, db.ForeignKey('sc_unit_bizs.id'))
    sc_unit_tec_id = db.Column(db.Integer, db.ForeignKey('sc_unit_tecs.id'))
    sc_external_unit_id = db.Column(db.Integer, db.ForeignKey('sc_external_units.id'))
    sc_equipment_infs = db.relationship('scEquipmentInf', backref='sc_inf', lazy='dynamic')
    sc_actions = db.relationship('scAction', backref='sc_inf', lazy='dynamic')
    sc_tasks = db.relationship('scTask', backref='sc_inf', lazy='dynamic')

class scLocation(db.Model):
    __tablename__ = 'sc_locations'
    id = db.Column(db.Integer, primary_key=True, index=True)
    layer_type = db.Column(db.Integer, db.ForeignKey('sc_domain_items.id'))
    name = db.Column(db.String(100), default="")
    lat = db.Column(db.Numeric(20, 16))
    lng = db.Column(db.Numeric(20, 16))
    latlg = db.Column(db.String(100), default="", index=True)
    scIconID = db.Column(db.Integer, db.ForeignKey('sc_icons.id'), index= True)
    address = db.Column(db.String(300), default="")
    phone = db.Column(db.String(15), default="")
    website = db.Column(db.String(50), default="")
    email = db.Column(db.String(50), default="")
    sc_city_province_id = db.Column(db.Integer, db.ForeignKey('sc_cities_provinces.id'))
    sc_district_id = db.Column(db.Integer, db.ForeignKey('sc_districts.id'))
    sc_town_id = db.Column(db.Integer, db.ForeignKey('sc_towns.id'))
    # sc_icon_id = db.Column(db.Integer, db.ForeignKey('sc_icons.id'))
    sc_photos = db.relationship('scPhoto', backref='sc_location', lazy='dynamic')
    sc_infs = db.relationship('scInf', backref='sc_location', lazy='dynamic')
    scTopicID = db.Column(db.Integer, db.ForeignKey('sc_topics.id'), index=True)

class scContact(db.Model):
    __tablename__ = 'sc_contacts'
    id = db.Column(db.Integer, primary_key=True, index=True)
    fullname =  db.Column(db.String(200), unique=False)
    email = db.Column(db.String(200), unique=False)
    phone = db.Column(db.String(20), unique=False)
    address = db.Column(db.String(200), unique=False)

    sc_contract_id = db.Column(db.Integer, db.ForeignKey('sc_contracts.id'))
    sc_ship_id = db.Column(db.Integer, db.ForeignKey('sc_ships.id'))
    sc_member_id =  db.Column(db.Integer, db.ForeignKey('sc_members.id'),unique=True)
    sc_external_unit_id = db.Column(db.Integer, db.ForeignKey('sc_external_units.id'))
    sc_unit_id  = db.Column(db.Integer, db.ForeignKey('sc_units.id'))
    entityComplex = db.Column(db.String(64000), index=True, default = None, nullable=True)
    sc_request_forms = db.relationship('scRequestForm', backref='sc_contact', lazy='dynamic')
    scNotes = db.relationship('scNote', backref="sc_contact", lazy="dynamic")
    sc_equipmentxs = db.relationship('scEquipmentX', backref="sc_contact", lazy="dynamic")
    

    @staticmethod
    def get_choice(no_choice = True):
        choices = [(g.id, '{} - {}'.format( g.fullname, g.sc_unit.name)) for g in scContact.query.filter(scContact.sc_unit_id>0).all()]
        if no_choice:
            choices.insert(0,(-1,'No choice'))
        return choices

    def as_dict(self):
       return {c.name: getattr(self, c.name) for c in self.__table__.columns}
    
    def save_entityComplex(self):
        rec = self.as_dict()
        del rec['entityComplex']
        keys = []
        for key, value in rec.items():
            if isinstance(value, datetime):
                keys.append(key)
        for key in keys:
            del rec[key]
        entityComplex = " ".join(str(element) for element in rec.values())
        self.entityComplex = entityComplex.lower()

        collection = 'scContact'
        link = url_for('sc.contact', id = self.id)
        entityComplex = self.entityComplex
        s_entityComplex = '{}'.format(self.as_dict())
        scEntityComplex().update(collection=collection, link = link, entityComplex = entityComplex, s_entityComplex = s_entityComplex)


class scContract(db.Model):
    __tablename__ = 'sc_contracts'
    id = db.Column(db.Integer, primary_key=True, index=True)
    code = db.Column(db.String(200))
    sign_date = db.Column(db.DateTime)
    start_date = db.Column(db.DateTime)
    end_date = db.Column(db.DateTime)
    sc_shipowner_id = db.Column(db.Integer, db.ForeignKey('sc_shipowners.id'))
    status = db.Column(db.Integer, db.ForeignKey('sc_domain_items.id'))
    sc_external_unit_id = db.Column(db.Integer, db.ForeignKey('sc_external_units.id'))
    sc_attachments = db.relationship('scAttachment', backref="sc_contract", lazy="dynamic")
    sc_contract_annexes = db.relationship("scContractAnnex", backref="sc_contract", lazy="dynamic")
    sc_telephones = db.relationship('scTelephone', backref="sc_contract", lazy="dynamic")
    sc_boxs = db.relationship('scBox', backref="sc_contract", lazy="dynamic")
    sc_contacts = db.relationship('scContact', backref="sc_contract", lazy="dynamic")
    entityComplex = db.Column(db.String(64000), index=True, default = None, nullable=True)
    sc_equipmentxs = db.relationship('scEquipmentX', backref='sc_contract', lazy='dynamic')
    sc_request_forms = db.relationship('scRequestForm', backref='sc_contract', lazy='dynamic')

    def as_dict(self):
       return {c.name: getattr(self, c.name) for c in self.__table__.columns}
    
    def save_entityComplex(self):
        rec = self.as_dict()
        del rec['entityComplex']
        keys = []
        for key, value in rec.items():
            if isinstance(value, datetime):
                keys.append(key)
        for key in keys:
            del rec[key]
        entityComplex = " ".join(str(element) for element in rec.values())
        self.entityComplex = entityComplex.lower()

        collection = 'scContract'
        link = url_for('sc.contract', id = self.id)
        entityComplex = self.entityComplex
        s_entityComplex = '{}'.format(self.as_dict())
        scEntityComplex().update(collection=collection, link = link, entityComplex = entityComplex, s_entityComplex = s_entityComplex)

    def get_url(self):
        from flask import url_for
        return url_for('sc.contract', id = self.id)
    
    def delete_file(self, external_id=0):
        scAttachment.delete_attachment(id=external_id)
        return self.get_url()
    
    @staticmethod
    def get_choice(no_choice = True):
        choices = [(g.id, g.code) for g in scContract.query.all()]
        if no_choice:
            choices.insert(0,(-1,'No choice'))
        return choices

class scContractAnnex(db.Model):
    __tablename__ = 'sc_contract_annexes'
    id = db.Column(db.Integer, primary_key=True, index=True)
    code = db.Column(db.String(200))
    sign_date = db.Column(db.DateTime)
    start_date = db.Column(db.DateTime)
    end_date = db.Column(db.DateTime)
    status = db.Column(db.Integer, db.ForeignKey('sc_domain_items.id'))
    sc_contract_id = db.Column(db.Integer, db.ForeignKey('sc_contracts.id'))
    sc_attachments = db.relationship('scAttachment', backref="sc_contract_annex", lazy="dynamic")

class scPhoto(db.Model):
    __tablename__ = 'sc_photos'
    id = db.Column(db.Integer, primary_key=True, index=True)
    caption = db.Column(db.String(50))
    upload_by = db.Column(db.Integer, db.ForeignKey('users.id'))
    sc_member_id = db.Column(db.Integer, db.ForeignKey('sc_members.id'))
    enable = db.Column(db.Boolean, default=True)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    model = db.Column(db.String(50))
    external_id = db.Column(db.Integer)
    sc_action_id = db.Column(db.Integer, db.ForeignKey('sc_actions.id'))
    sc_task_id = db.Column(db.Integer, db.ForeignKey('sc_tasks.id'))
    sc_port_id = db.Column(db.Integer, db.ForeignKey('sc_ports.id'))
    sc_point_id = db.Column(db.Integer, db.ForeignKey('sc_points.id'))
    sc_journey_id = db.Column(db.Integer, db.ForeignKey('sc_journeys.id'))
    sc_location_id = db.Column(db.Integer, db.ForeignKey('sc_locations.id'))
    scTopicID = db.Column(db.Integer, db.ForeignKey('sc_topics.id'), index=True)

    # scPoint, scJourney
    def get_image_real_path(self, size=-1):
        try:
            id = int(self.id)
            sizes = [(256, '_l.png'), (128, '_m.png'), (64, '_s.png'), (-1, '_o.png')]
            filename = str(id) + '_o.png'
            folder = str(int(int(id) / app.config["MAX_IMAGES_PER_FOLDER"]))
            for _size, postfix in sizes:
                print(_size)
                if size == _size:
                    filename = str(id) + postfix
                    break
            image_path = os.path.join(app.config["IMAGES_UPLOAD_DIR"], folder, filename)
            if not os.path.exists(image_path):
                return ''
            return image_path
        except:
            return ''

    def get_image_path(self, size=-1):
        try:
            id = int(self.id)
            sizes = [(256, '_l.png'), (128, '_m.png'), (64, '_s.png'), (-1, '_o.png')]
            filename = str(id) + '_o.png'
            folder = str(int(int(id) / app.config["MAX_IMAGES_PER_FOLDER"]))
            for _size, postfix in sizes:
                print(_size)
                if size == _size:
                    filename = str(id) + postfix
                    break
            image_path = os.path.join(app.config["IMAGES_UPLOAD_DIR"], folder, filename)
            if not os.path.exists(image_path):
                return url_for('static', filename='images/default.png')
            return url_for('static', filename='uploads/' + folder + '/' + filename)
        except:
            return url_for('static', filename='images/default.png')
    @staticmethod
    def save_image(id, file):
        from libs.cloudCameras import oEventID
        from libs.functions import name_to_unique
        from libs.cloudCameras.mgFiles import mgFileSave
        o_current = scPhoto.query.filter_by(id=id).first()
        try:
            external_id = oEventID()
            mgFileSave(id=external_id, file=file)
            o_current.external_id = external_id
            db.session.commit()
        except:
            db.session.rollback()
            pass
    @staticmethod
    def delete_image(image_id):
        try:
            _attachement = scPhoto.query.filter_by(id=image_id).first()
            if _attachement:
                _attachement.enable = False
                db.session.commit()
        except:
            db.session.rollback()
            pass
        return True
        

class scIcon(db.Model):
    __tablename__ = 'sc_icons'
    id = db.Column(db.Integer, primary_key=True, index=True)
    name = db.Column(db.String(20))
    sc_sub_categories = db.relationship('scSubCategory', backref='sc_icon', lazy='dynamic')
    sc_domain_items = db.relationship('scDomainItem', backref='sc_icon', lazy='dynamic')
    sc_locations = db.relationship('scLocation', backref='sc_icon', lazy='dynamic')

    def get_icon_url(self):
        return url_for('static', filename='images/icons/'+self.name)

class scAttachment(db.Model):
    __tablename__ = 'sc_attachments'
    id = db.Column(db.Integer, primary_key=True, index=True)
    name = db.Column(db.String(500))
    sc_contract_id = db.Column(db.Integer, db.ForeignKey('sc_contracts.id'))
    sc_contract_annex_id = db.Column(db.Integer, db.ForeignKey('sc_contract_annexes.id'))
    external_id = db.Column(db.Integer, index=True)
    enable = db.Column(db.Boolean, default=True)
    scTopicID = db.Column(db.Integer, db.ForeignKey('sc_topics.id'), index=True)

    def as_dict(self):
        return False

    @staticmethod
    def search(text=''):
        resp = []
        from libs.cloudCameras import mgs
        mgTextExtract = mgs['mgTextExtract']
        query = {"$text": {"$search": text}}
        query = {'textExtract': {'$regex': text, '$options': 'i'}}
        events = mgTextExtract.find(query).limit(10)
        for event in events:
            id = event['id']
            textExtract = event['textExtract']
            # print(textExtract, id)
            rc = scAttachment.query.filter_by(id=id).first()
            if rc:
                item = {}
                item['collection'] = 'scAttachment'
                item['entityComplex'] = 'filename: <a href ="{}" target="_blank"><b>{}</b></a> <br> '.format(url_for('mgfile_get', id = rc.external_id),rc.name)
                if rc.scTopicID:
                    item['link'] = url_for('sc.topic', id = rc.scTopic.id)
                    item['entityComplex'] += 'Topic: <a href ="{}" target="_blank"><b>{}</b></a> <br> '.format(url_for('sc.topic', id = rc.scTopic.id),rc.scTopic.name)
                    item['entityComplex'] += 'Topic Type: <b>{}</b><br> '.format(rc.scTopic.sc_topic_type.name)
                elif rc.sc_contract_id:
                    item['link'] = url_for('sc.contract', id = rc.sc_contract.id)
                else:
                    item['link'] = '#'
                import re
                subs = text
                repl = '<mark>{}</mark>'.format(text)
                compiled = re.compile(re.escape(subs), re.IGNORECASE)
                textExtract = compiled.sub(repl, textExtract)
                # textExtract = textExtract.replace(text, '<mark>{}</mark>'.format(text))
                item['entityComplex'] +=textExtract[0:1024]
                if rc.enable:
                    resp.append(item)
            pass
        pass
        return resp

    @staticmethod
    def save_attachment(id, file):
        from libs.cloudCameras import oEventID
        from libs.functions import name_to_unique
        from libs.cloudCameras.mgFiles import mgFileSave
        o_current = scAttachment.query.filter_by(id=id).first()
        try:
            external_id = oEventID()
            mgFileSave(id=external_id, file=file)
            o_current.external_id = external_id
            db.session.commit()
            scAttachment().extractText(id=id, external_id=external_id)
        except:
            db.session.rollback()
            pass
    @staticmethod
    def extractText(id, external_id):
        from libs.textLibs import oTextExtractFile
        from libs.cloudCameras import mgs
        from libs.cloudCameras.mgFiles import mgFileFind
        try:
            _kbImg = mgFileFind(external_id)
            file = _kbImg['file']
            mgTextExtract = mgs['mgTextExtract']
            ocr = oTextExtractFile(file=file)
            ocr.submit()
            if ocr.text!='':
                params = {}
                params['id'] = id
                params['textExtract'] = ocr.RefineText()
                req = mgTextExtract.insert_one(params)
                pass
        except:
            pass
    
    @staticmethod
    def delete_attachment(attachment_id):
        try:
            _attachement = scAttachment.query.filter_by(id=attachment_id).first()
            if _attachement:
                _attachement.enable = False
                db.session.commit()
        except:
            db.session.rollback()
            pass
        return True
    

    def get_attachment_path(self, attachment_name=None):
        id = int(self.id)
        from libs.cloudCameras.mgFiles import mgFileFind
        return url_for('mgfile_get', id=self.external_id)
    
# for dossier
    

class scTopicType(db.Model):
    __tablename__ = 'sc_topic_types'
    id = db.Column(db.Integer, primary_key=True, index=True)
    code = db.Column(db.String(50), unique=True, nullable=True)
    name = db.Column(db.String(50), nullable=False)
    note = db.Column(db.String(2000), default='')
    @staticmethod
    def get_choice(no_choice = True):
        choices = [(g.id, g.code) for g in scTopicType.query.all()]
        if no_choice:
            choices.insert(0,(-1,'No choice'))
        return choices
    sc_topics = db.relationship('scTopic', backref='sc_topic_type', lazy='dynamic')
    

class scTopic(db.Model):
    __tablename__ = 'sc_topics'
    id = db.Column(db.Integer, primary_key=True, index=True)
    name = db.Column(db.String(50), index=True)
    description = db.Column(db.String(64000), index=True, default = None, nullable=True)
    status = db.Column(db.Integer, db.ForeignKey('sc_domain_items.id'), index=True)
    scTopicTpyeID = db.Column(db.Integer, db.ForeignKey('sc_topic_types.id'), index=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), index=True, default = None)
    # targetID = db.Column(db.Integer, db.ForeignKey('target_kb.id'), index=True, default = None, nullable=True)
    note = db.Column(db.String(256), index=True)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)

    # MapTargets = db.relationship('MapTarget', backref='MapTopic', lazy='dynamic')
    scUsers = db.relationship('scUser', backref='scTopic', lazy='dynamic')
    scActions = db.relationship('scAction', backref='scTopic', lazy='dynamic')
    scTasks = db.relationship('scTask', backref='scTopic', lazy='dynamic')
    scComments = db.relationship('scComment', backref='scTopic', lazy='dynamic')
    scLocations = db.relationship('scLocation', backref='scTopic', lazy='dynamic')
    scPhotos = db.relationship('scPhoto', backref='scTopic', lazy='dynamic')
    scAttachments = db.relationship('scAttachment', backref='scTopic', lazy='dynamic')
    scEquipmentXscTopics = db.relationship('scEquipmentXscTopic', backref="scTopic", lazy="dynamic")

    def set_note(self, note):
        if not self.id:
            return True
        add_list = []
        new_eqs = []
        if note is None or len(note) == 0:
            pass
        else:
            _ss = note.split(',')
            for _s in _ss:
                try:
                    _i = int(_s)
                    new_eqs.append(_i)
                except:
                    pass
        old_eqs = []
        _ids = scEquipmentXscTopic.query.filter(scEquipmentXscTopic.sc_topic_id==self.id).all()
        for _id in _ids:
            old_eqs.append(_id.sc_equipmentx_id)
            pass
        for id in old_eqs:
            if id not in new_eqs:
                scEquipmentXscTopic.query.filter(scEquipmentXscTopic.sc_equipmentx_id == id).delete()
                db.session.commit()
                # delete relations
                pass
        for id in new_eqs:
            if id in old_eqs:
                add_list.append(id)
                pass
            else:
                _x = scEquipmentX.query.filter_by(id=id).first()
                if _x:
                    o_new = scEquipmentXscTopic()
                    o_new.sc_topic_id = self.id
                    o_new.sc_equipmentx_id = _x.id
                    db.session.add(o_new)
                    db.session.commit()
                    add_list.append(id)
        self.note = ','.join(str(x) for x in add_list)
        return ','.join(str(x) for x in add_list)
        pass

    def getEquipments(self):
        resp = []
        for item in self.scEquipmentXscTopics:
            resp.append(item.sc_equipmentx)
        return resp
    def getFiles(self):
        resp = []
        for item in self.scAttachments:
            resp.append(item)
        return resp
    def getRelatedTopic(self):
        resp = []
        ids = []
        rds = self.getEquipments()
        for rd in rds:
            for item in rd.scEquipmentXscTopics:
                if item.sc_topic_id not in ids:
                    ids.append(item.sc_topic_id)
        for id in ids:
            item = scTopic.query.filter_by(id=id).first()
            if item:
                resp.append(item)
        return resp
    
    @staticmethod
    def set_choices(form):
        if form.scTopicTpyeID.data ==-1:
            form.scTopicTpyeID.data = None
        return form
    @staticmethod
    def update_choices(form):
        form.scTopicTpyeID.choices = scTopicType().get_choice()
        return form

    def __repr__(self):
        return '<sc_topics {}>'.format(self.id)

class scUser(db.Model):
    __tablename__ = 'sc_users'
    id = db.Column(db.Integer, primary_key=True, index=True)
    scTopicID = db.Column(db.Integer, db.ForeignKey('sc_topics.id'), index=True)
    UserID = db.Column(db.Integer, db.ForeignKey('users.id'), index=True, default = None)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    def __repr__(self):
        return '<sc_users {}>'.format(self.id)

class scComment(db.Model):
    __tablename__ = 'sc_comments'
    id = db.Column(db.Integer, primary_key=True, index=True)
    start_date = db.Column(db.DateTime)
    end_date = db.Column(db.DateTime)
    title = db.Column(db.String(200), index=True)
    content = db.Column(db.String(2000), default='', index=True)
    diary_status = db.Column(db.Integer, db.ForeignKey('sc_domain_items.id'))
    scTopicID = db.Column(db.Integer, db.ForeignKey('sc_topics.id'), index=True)
    UserID = db.Column(db.Integer, db.ForeignKey('users.id'), index=True, default = None)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    entityComplex = db.Column(db.String(64000), index=True, default = None, nullable=True)

    def as_dict(self):
       return {c.name: getattr(self, c.name) for c in self.__table__.columns}
    
    def save_entityComplex(self):
        rec = self.as_dict()
        del rec['entityComplex']
        del rec['timestamp']
        del rec['start_date']
        del rec['end_date']
        entityComplex = " ".join(str(element) for element in rec.values())
        self.entityComplex = entityComplex.lower()

        collection = 'scDiary'
        link = url_for('sc.topic', id = self.scTopic.id)
        entityComplex = self.entityComplex
        s_entityComplex = "topic: <b>{}</b><br> {}".format(self.scTopic.name, self.as_dict())
        scEntityComplex().update(collection=collection, link = link, entityComplex = entityComplex, s_entityComplex = s_entityComplex)
        
    def __repr__(self):
        return '<sc_comments {}>'.format(self.id)

class scCountry(db.Model):
    __tablename__ = 'sc_countries'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), unique=True)
    code = db.Column(db.String(3), unique=True)
    sc_polygon_id = db.Column(db.Integer, db.ForeignKey('sc_polygons.id'))

    sc_cities_provinces = db.relationship('scCityProvince', backref='sc_country', lazy='dynamic')

class scCityProvince(db.Model):
    __tablename__ = 'sc_cities_provinces'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), unique=True)
    sc_country_id = db.Column(db.Integer, db.ForeignKey('sc_countries.id'))
    sc_polygon_id = db.Column(db.Integer, db.ForeignKey('sc_polygons.id'))

    sc_districts = db.relationship('scDistrict', backref='sc_city_province', lazy='dynamic')
    sc_ports = db.relationship('scPort', backref='sc_city_province', lazy='dynamic')


class scDistrict(db.Model):
    __tablename__ = 'sc_districts'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50))
    id_city = db.Column(db.Integer, db.ForeignKey('sc_cities_provinces.id'))
    sc_polygon_id = db.Column(db.Integer, db.ForeignKey('sc_polygons.id'))

    towns = db.relationship('scTown', backref='sc_district', lazy='dynamic')

class scTown(db.Model):
    __tablename__ = 'sc_towns'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50))
    id_district = db.Column(db.Integer, db.ForeignKey('sc_districts.id'))
    sc_polygon_id = db.Column(db.Integer, db.ForeignKey('sc_polygons.id'))

class scZone(db.Model):
    __tablename__ = 'sc_zones'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50))
    sc_polygon_id = db.Column(db.Integer, db.ForeignKey('sc_polygons.id'))


class scPolygon(db.Model):
    __tablename__ = 'sc_polygons'
    id = db.Column(db.Integer, primary_key=True)
    polygon = db.Column(db.String(1000000))
    sc_city_provinces = db.relationship('scCityProvince', backref='sc_polygon', lazy='dynamic')
    sc_districts = db.relationship('scDistrict', backref='sc_polygon', lazy='dynamic')
    sc_towns = db.relationship('scTown', backref='sc_polygon', lazy='dynamic')
    sc_countries = db.relationship('scCountry', backref='sc_polygon', lazy='dynamic')
    sc_zones = db.relationship('scZone', backref='sc_polygon', lazy='dynamic')

# scLocation Bến cảng
class scPort(db.Model):
    __tablename__ = 'sc_ports'
    id = db.Column(db.Integer, primary_key=True, index=True)
    name = db.Column(db.String(100), default="")
    latitude = db.Column(db.Numeric(20, 16))
    longitude = db.Column(db.Numeric(20, 16))
    type = db.Column(db.String(100), default="")
    address = db.Column(db.String(250))  #Địa chỉ
    phone_number = db.Column(db.String(50))  #Số điện thoại cố định/ di động
    fax_number = db.Column(db.String(50))  #Số điện thoại cố định/ di động
    website = db.Column(db.String(50), default="")
    email = db.Column(db.String(50), default="")
    sc_city_province_id = db.Column(db.Integer, db.ForeignKey('sc_cities_provinces.id'))
    sc_district_id = db.Column(db.Integer, db.ForeignKey('sc_districts.id'))
    sc_town_id = db.Column(db.Integer, db.ForeignKey('sc_towns.id'))

    sc_photos = db.relationship('scPhoto', backref='sc_port', lazy='dynamic')

# scPoint
class scPoint(db.Model):
    __tablename__ = 'sc_points'
    id = db.Column(db.Integer, primary_key=True, index=True)
    latitude = db.Column(db.Numeric(20, 16))
    longitude = db.Column(db.Numeric(20, 16))
    # latitude = db.Column(db.Numeric(20, 16), default=0.0)
    speed = db.Column(db.Integer, default=0)
    yyyymmdd = db.Column(db.String(100), default="")
    hhmmss = db.Column(db.String(100), default="")
    sc_box_id = db.Column(db.Integer, db.ForeignKey('sc_boxs.id'))
    sc_port_id = db.Column(db.Integer, db.ForeignKey('sc_ports.id'))
    sc_journey_id = db.Column(db.Integer, db.ForeignKey('sc_journeys.id'))

    sc_photos = db.relationship('scPhoto', backref='sc_point', lazy='dynamic')
    sc_soss = db.relationship('scSOS', backref='sc_point', lazy='dynamic')

    # mmsi = db.Column(db.Integer, default=0, index=True)
    mmsi = db.Column(db.String(150), index=True)#Số IMO
    timestamp = db.Column(db.DateTime, default=datetime.utcnow, index=True)

    @staticmethod
    def onePoint(mmsi = None, lat = None, lon=None):
        print('0')
        if mmsi is None or lat is None or lon is None:
            return False
        try:
            mmsi = str(mmsi).strip().lower()
            if mmsi =='':
                return False
            from datetime import datetime
            _date = datetime.fromtimestamp(datetime.utcnow().timestamp()-1800)
            rc_point = scPoint.query.filter(and_(scPoint.mmsi == mmsi, scPoint.timestamp>_date)).first()
            if rc_point:
                return False
            rc = scShip.query.filter(scShip.mmsi == mmsi).first()
            if not rc: return False
            sc_ship_id = rc.id
            rc = scJourney.query.filter(and_(scJourney.sc_ship_id == sc_ship_id, scJourney.enable == True)).first()
            if not rc: return False
            sc_journey_id = rc.id
            if not rc_point:
                _point = scPoint()
                _point.longitude = float(lon)
                _point.latitude = float(lat)
                from time import time
                from datetime import datetime
                from time import strftime, localtime
                from decimal import Decimal
                ts = time()
                event_time = datetime.utcnow().timestamp()
                utc_offset = (datetime.fromtimestamp(ts) - datetime.utcfromtimestamp(ts)).total_seconds()
                date = datetime.fromtimestamp(Decimal(event_time)+Decimal(utc_offset))
                yyyymmdd = date.strftime("%Y%m%d")
                hhmmss = date.strftime("'%H%M%S")
                _point.yyyymmdd = yyyymmdd
                _point.hhmmss = hhmmss
                _point.mmsi = str(mmsi).strip()
                _point.sc_journey_id = sc_journey_id
                db.session.add(_point)
                db.session.commit()
                pass
        except Exception as e:
            print(str(e))

            return False
        pass



# scGpsBox
class scGpsBox(db.Model):
    __tablename__ = 'sc_gpsboxs'
    id = db.Column(db.Integer, primary_key=True)
    sc_box_id = db.Column(db.Integer, db.ForeignKey('sc_boxs.id'))
    type = db.Column(db.String(1))
    yyyymmdd = db.Column(db.String(8))
    hhmmss = db.Column(db.String(6))
    latitude = db.Column(db.String(20))
    longitude = db.Column(db.String(20))
    speed = db.Column(db.String(20))
    def __repr__(self):
        return '<GPS {} {} {}>'.format(self.id, self.SYSTEMID, self.yyyymmdd)

# scJourney
class scJourney(db.Model):
    __tablename__ = 'sc_journeys'
    id = db.Column(db.Integer, primary_key=True)
    journey_name = db.Column(db.String(50))
    start_date = db.Column(db.DateTime)
    end_date = db.Column(db.DateTime)
    enable = db.Column(db.Boolean, default=True, nullable=False)
    sc_ship_id = db.Column(db.Integer, db.ForeignKey('sc_ships.id'))
    sc_box_id = db.Column(db.Integer, db.ForeignKey('sc_boxs.id'))
    sc_captain_id = db.Column(db.Integer, db.ForeignKey('sc_captains.id'))

    sc_points = db.relationship('scPoint', backref='sc_journey', lazy='dynamic')
    sc_photos = db.relationship('scPhoto', backref='sc_journey', lazy='dynamic')
    def getPoints(self):
        items = scPoint.query.filter(scPoint.sc_journey_id==self.id).order_by(scPoint.id.desc()).limit(4*24*180)
        return items

class scNotify(db.Model):
    __tablename__ = 'sc_notifies'
    id = db.Column(db.Integer, primary_key=True)
    message  = db.Column(db.String(50))
    message_from  = db.Column(db.String(50))
    sc_ship_id  = db.Column(db.Integer, db.ForeignKey('sc_ships.id'))
    yyyymmdd  = db.Column(db.String(50))
    hhmmss  = db.Column(db.String(50))
    utc_time = db.Column(db.Integer, default=0)
    send  = db.Column(db.String(50))
    enable = db.Column(db.Boolean, default=True, nullable=False ,index=True)
    def __repr__(self):
        return '<scNotify {}>'.format(self.id)

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        event_time = datetime.utcnow().timestamp()
        ts = time()
        utc_offset = (datetime.fromtimestamp(ts) - datetime.utcfromtimestamp(ts)).total_seconds()
        date = datetime.fromtimestamp(Decimal(event_time)+Decimal(utc_offset))
        yyyymmdd = date.strftime("%Y%m%d")
        hhmmss = date.strftime("%H%M%S")
        utc_time = int(ts)
        if not self.id:
            self.yyyymmdd = yyyymmdd
            self.hhmmss = hhmmss
            self.utc_time = utc_time

class scSosNotify(db.Model):
    __tablename__ = 'sc_sosnotifies'
    id = db.Column(db.Integer, primary_key=True)
    sc_ship_id  = db.Column(db.Integer, db.ForeignKey('sc_ships.id'))
    sc_sos_id = db.Column(db.Integer, db.ForeignKey('sc_soss.id'))
    sc_member_id = db.Column(db.Integer, db.ForeignKey('sc_members.id'))
    message  = db.Column(db.String(50))
    yyyymmdd  = db.Column(db.String(50))
    hhmmss  = db.Column(db.String(50))
    utc_time = db.Column(db.Integer, default=0)
    enable = db.Column(db.Boolean, default=True, nullable=False ,index=True)
    def __repr__(self):
        return '<scSosNotify {}>'.format(self.id)

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        event_time = datetime.utcnow().timestamp()
        ts = time()
        utc_offset = (datetime.fromtimestamp(ts) - datetime.utcfromtimestamp(ts)).total_seconds()
        date = datetime.fromtimestamp(Decimal(event_time)+Decimal(utc_offset))
        yyyymmdd = date.strftime("%Y%m%d")
        hhmmss = date.strftime("%H%M%S")
        utc_time = int(ts)
        if not self.id:
            self.yyyymmdd = yyyymmdd
            self.hhmmss = hhmmss
            self.utc_time = utc_time


class scSOS(db.Model):
    __tablename__ = 'sc_soss'
    id = db.Column(db.Integer, primary_key=True)
    caption  = db.Column(db.String(50))
    sc_ship_id  = db.Column(db.Integer, db.ForeignKey('sc_ships.id'))
    sc_point_id = db.Column(db.Integer, db.ForeignKey('sc_points.id'))
    yyyymmdd = db.Column(db.String(8))
    hhmmss = db.Column(db.String(6))
    utc_time = db.Column(db.Integer, default=0)
    user_id = db.Column(db.Integer, db.ForeignKey('sc_boxs.id'))
    sc_member_id = db.Column(db.Integer, db.ForeignKey('sc_members.id'))
    enable = db.Column(db.Boolean, default=True, nullable=False, index=True)
    def __repr__(self):
        return '<scSOS {}>'.format(self.id)
    
    sc_sosnotifies = db.relationship("scSosNotify", backref="sc_sos", lazy="dynamic")

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        event_time = datetime.utcnow().timestamp()
        ts = time()
        utc_offset = (datetime.fromtimestamp(ts) - datetime.utcfromtimestamp(ts)).total_seconds()
        date = datetime.fromtimestamp(Decimal(event_time)+Decimal(utc_offset))
        yyyymmdd = date.strftime("%Y%m%d")
        hhmmss = date.strftime("%H%M%S")
        utc_time = int(ts)
        if not self.id:
            self.yyyymmdd = yyyymmdd
            self.hhmmss = hhmmss
            self.utc_time = utc_time
    
    def UpdateNotify(self):
        if not self.id:
            return False
        if not self.sc_ship_id:
            return False
        members = self.sc_ship.getMembers()
        if len(members)==0:
            return False
        for member in members:
            print('sent notify to member id: {}'.format(member.id))
            xNotify = scSosNotify()
            xNotify.enable = True
            xNotify.sc_ship_id = self.sc_ship_id
            xNotify.sc_sos_id = self.id
            xNotify.sc_member_id = member.id
            xNotify.message = 'SOS {} from '.format('ON' if self.enable else 'OFF')+self.sc_ship.ship_name
            try:
                db.session.add(xNotify)
                db.session.commit()
            except Exception as e:
                db.session.rollback()
                return False
        pass
        from libs.sos import oneSOStoMQTT
        try:
            print('add one to oneSOStoMQTT 1')
            if self.sc_ship_id:
                print('add one to oneSOStoMQTT 2')
                if self.sc_ship.mmsi:
                    mmsi = self.sc_ship.mmsi
                    print('add one to oneSOStoMQTT 3. mmsi {} enable {}'.format(mmsi, self.enable))
                    oneSOStoMQTT(mmsi=mmsi, sos=self.enable)
        except:
            pass
        return True


    def getMembers(self):
        ids = []
        resp = []
        if self.sc_ship:
            for item in self.sc_ship.sc_contacts:
                if item.scmember:
                    ids.append(item.scmember.id)
                    resp.append(item.scmember)

            if self.sc_ship.sc_shipowner:
                if self.sc_ship.sc_shipowner.scmember:
                    item = self.sc_ship.sc_shipowner.scmember
                    if item.id not in ids:
                        ids.append(item.id)
                        resp.append(item)

                pass
            if self.sc_ship.sc_captain:
                if self.sc_ship.sc_captain.scmember:
                    item = self.sc_ship.sc_captain.scmember
                    if item.id not in ids:
                        ids.append(item.id)
                        resp.append(item)  
        return resp   
               

        pass

class scCCTV(db.Model):
    __tablename__ = 'sc_cctvs'
    id = db.Column(db.Integer, primary_key=True)
    sc_ship_id  = db.Column(db.Integer, db.ForeignKey('sc_ships.id'))
    latitude = db.Column(db.Numeric(20, 16))
    longitude = db.Column(db.Numeric(20, 16))
    cameraid = db.Column(db.String(50))
    img_path = db.Column(db.String(128))
    utc_time = db.Column(db.String(128))
    def __repr__(self):
        return '<CCTV {} {} {}>'.format(self.id, self.SYSTEMID, self.cameraid)


    
# ----------------------------------------------------------------------------------------------------|
# -------------------------------------- seacom model ------------------------------------------------+
# ----------------------------------------------------------------------------------------------------|



# Table 2. Chủ tàu
class scShipOwner(db.Model):
    __tablename__ = 'sc_shipowners'
    id = db.Column(db.Integer, primary_key=True, index=True)
    full_name = db.Column(db.String(50))# Họ và tên not null
    id_number = db.Column(db.String(50)) #Số chứng minh nhân dân/số thẻ căn cước
    address = db.Column(db.String(250)) #Địa chỉ
    phone_number= db.Column(db.String(50)) #Số điện thoại cố định/di động
    fax_number = db.Column(db.String(50))#Số Fax
    email_address = db.Column(db.String(50))#Địa chỉ email

    sc_member_id =  db.Column(db.Integer, db.ForeignKey('sc_members.id'))
    
    sc_contracts = db.relationship("scContract", backref="sc_shipowner", lazy="dynamic")
    sc_ships = db.relationship("scShip", backref="sc_shipowner", lazy="dynamic")
    entityComplex = db.Column(db.String(64000), index=True, default = None, nullable=True)

    def as_dict(self):
       return {c.name: getattr(self, c.name) for c in self.__table__.columns}
    
    def save_entityComplex(self):
        rec = self.as_dict()
        del rec['entityComplex']
        keys = []
        for key, value in rec.items():
            if isinstance(value, datetime):
                keys.append(key)
        for key in keys:
            del rec[key]
        entityComplex = " ".join(str(element) for element in rec.values())
        self.entityComplex = entityComplex.lower()

        collection = 'scShipOwner'
        link = url_for('sc.shipowner', id = self.id)
        entityComplex = self.entityComplex
        s_entityComplex = '{}'.format(self.as_dict())
        scEntityComplex().update(collection=collection, link = link, entityComplex = entityComplex, s_entityComplex = s_entityComplex)

# Table 3. Tàu cá
from libs.cloudCameras.mgFiles import mgCompanyFind, mgCompanyInformations, mgGetLastInfor, mgAisInformations 
class scShip(db.Model):
    __tablename__ = 'sc_ships'
    id = db.Column(db.Integer, primary_key=True, index=True)
    ship_name = db.Column(db.String(150))
    register_number = db.Column(db.String(150))
    imo = db.Column(db.String(150), index=True)#Số IMO
    mmsi = db.Column(db.String(150), index=True)#Số IMO
    callsign = db.Column(db.String(150), index=True)#Hô hiệu
    place_register= db.Column(db.String(150)) #Nơi đăng ký
    port_register = db.Column(db.String(150))#Cảng đăng ký
    sub_port_register = db.Column(db.String(150))#Cảng cá phụ
    main_biz = db.Column(db.String(150)) #Nghề chính
    speed_1 = db.Column(db.String(50))#Vận tốc đánh bắt
    speed_2 = db.Column(db.String(50))#Vận tốc hành trình
    speed_max = db.Column(db.String(50))# Vận tốc tối đa
    dwt = db.Column(db.String(50))#Tổng trọng tải
    max_length = db.Column(db.String(50))#Chiều dài lớn nhất
    max_width = db.Column(db.String(50))#Chiều rộng lớn nhất
    draught = db.Column(db.String(50)) #Mớn nước
    main_machine_capacity = db.Column(db.String(50)) #Công suất máy chính
    crew_numbers = db.Column(db.String(50)) # Số lượng thuyền viên

    sc_shipowner_id = db.Column(db.Integer, db.ForeignKey('sc_shipowners.id'))
    sc_captain_id = db.Column(db.Integer, db.ForeignKey('sc_captains.id'))

    sc_journeys = db.relationship("scJourney", backref="sc_ship", lazy="dynamic")
    sc_boxs = db.relationship("scBox", backref="sc_ship", lazy="dynamic")
    sc_contacts = db.relationship('scContact', backref="sc_ship", lazy="dynamic")
    sc_soss = db.relationship('scSOS', backref="sc_ship", lazy="dynamic")
    sc_members_ships = db.relationship('scMembersShips', backref="sc_ship", lazy="dynamic")
    sc_telephones = db.relationship('scTelephone', backref="sc_ship", lazy="dynamic") 

    entityComplex = db.Column(db.String(64000), index=True, default = None, nullable=True)

    def as_dict(self):
       return {c.name: getattr(self, c.name) for c in self.__table__.columns}
    
    def save_entityComplex(self):
        rec = self.as_dict()
        del rec['entityComplex']
        keys = []
        for key, value in rec.items():
            if isinstance(value, datetime):
                keys.append(key)
        for key in keys:
            del rec[key]
        entityComplex = " ".join(str(element) for element in rec.values())
        self.entityComplex = entityComplex.lower()

        collection = 'scShip'
        link = url_for('sc.ship', id = self.id)
        entityComplex = self.entityComplex
        s_entityComplex = '{}'.format(self.as_dict())
        scEntityComplex().update(collection=collection, link = link, entityComplex = entityComplex, s_entityComplex = s_entityComplex)
    
    def getJourneys(self):
        items = scJourney.query.filter(scJourney.sc_ship_id==self.id).order_by(scJourney.id.desc()).limit(5)
        return items

    def getMembers(self, isId = False):
        ids = []
        resp = []
    
        member = self.sc_shipowner.scmember
        if member.id not in ids:
            ids.append(member.id)
            resp.append(member)
        member = self.sc_captain.scmember
        if member.id not in ids:
            ids.append(member.id)
            resp.append(member)
        if self.sc_members_ships.count()>0:
            for item in self.sc_members_ships:
                if item.scmember:
                    if item.scmember.id not in ids:
                        member = item.scmember
                        if member.id not in ids:
                            ids.append(member.id)
                            resp.append(member)
        if isId:
            return ids
        return resp   

    def getLastInfor(self):
        resp = {}
        resp['status'] = 0
        resp['lastupdate'] = ''
        resp['lastimage'] = 0
        resp['gnss_on'] = 0
        resp['camera_on'] = 0
        resp['items'] = []
        _mmsi = 0
        if self.mmsi is not None:
            try:
                _mmsi = int(self.mmsi)
            except:
                pass
        if _mmsi == 0:
            return resp
        items = mgGetLastInfor(mmsi=_mmsi, raw=True)
        items = sorted(items, key=lambda d: d['gnss_date']) 
        resp['items'] = items

        # Check if we have any data at all for this MMSI
        if items:
            for item in items:
                _date = datetime.fromtimestamp(item['gnss_date'])
                # More flexible time window: consider status ON if data is within 24 hours
                if datetime.utcnow().timestamp() - _date.timestamp() < 24*60*60:  # 24 hours instead of 10 minutes
                    resp['status'] = 1
                resp['lastupdate'] = _date.strftime("%Y-%m-%d %H:%M:%S")
                if item['type'] =='camera':
                    resp['lastimage'] = item['id']
                    resp['camera_on'] = 1
                if item['type'] =='gnss':
                    resp['gnss_on'] = 1
        else:
            # No data found - this could mean:
            # 1. New Kingsat record that hasn't received data yet
            # 2. Antenna is actually offline
            # For now, we'll set status to 0 (red) but add a note
            resp['status'] = 0
            resp['lastupdate'] = 'No data received yet'
            resp['note'] = 'New Kingsat record - waiting for first data transmission'
        
        return resp
    # todo 
        
    

# Thuyền trưởng
class scCaptain(db.Model):
    __tablename__ = 'sc_captains'
    id = db.Column(db.Integer, primary_key=True, index=True)
    full_name = db.Column(db.String(50))# Họ và tên not null
    id_number = db.Column(db.String(50)) #Số chứng minh nhân dân/số thẻ căn cước
    address = db.Column(db.String(250))  #Địa chỉ
    phone_number = db.Column(db.String(50))  #Số điện thoại cố định/ di động
    fax_number = db.Column(db.String(50)) #Số Fax
    sc_member_id =  db.Column(db.Integer, db.ForeignKey('sc_members.id'))

    sc_ships = db.relationship("scShip", backref="sc_captain", lazy="dynamic")
    entityComplex = db.Column(db.String(64000), index=True, default = None, nullable=True)

    def as_dict(self):
       return {c.name: getattr(self, c.name) for c in self.__table__.columns}
    
    def save_entityComplex(self):
        rec = self.as_dict()
        del rec['entityComplex']
        keys = []
        for key, value in rec.items():
            if isinstance(value, datetime):
                keys.append(key)
        for key in keys:
            del rec[key]
        entityComplex = " ".join(str(element) for element in rec.values())
        self.entityComplex = entityComplex.lower()
        
        collection = 'scCaptain'
        link = url_for('sc.captain', id = self.id)
        entityComplex = self.entityComplex
        s_entityComplex = '{}'.format(self.as_dict())
        scEntityComplex().update(collection=collection, link = link, entityComplex = entityComplex, s_entityComplex = s_entityComplex)

# Seacom Box
class scBox(db.Model):
    __tablename__ = 'sc_boxs'
    id = db.Column(db.Integer, primary_key=True, index=True)
    seacom_id = db.Column(db.String(50) ,index=True,unique=True)
    manu_date = db.Column(db.DateTime)#Ngày SX
    warranty_startdate = db.Column(db.DateTime)
    warranty_enddate = db.Column(db.DateTime)
    warranty_valid = db.Column(db.Boolean, default=False, nullable=False)
    gps_infor = db.Column(db.String(250))
    iq_infor = db.Column(db.String(250))
    media_infor = db.Column(db.String(250))
    ipaddr_infor = db.Column(db.String(250))
    sc_ship_id =  db.Column(db.Integer, db.ForeignKey('sc_ships.id'), index=True,unique=True)
    sc_telephone_id = db.Column(db.Integer, db.ForeignKey('sc_telephones.id'))
    sc_contract_id = db.Column(db.Integer, db.ForeignKey('sc_contracts.id'))
    entityComplex = db.Column(db.String(64000), index=True, default = None, nullable=True)

    def as_dict(self):
       return {c.name: getattr(self, c.name) for c in self.__table__.columns}
    
    def save_entityComplex(self):
        rec = self.as_dict()
        del rec['entityComplex']
        keys = []
        for key, value in rec.items():
            if isinstance(value, datetime):
                keys.append(key)
        for key in keys:
            del rec[key]
        entityComplex = " ".join(str(element) for element in rec.values())
        self.entityComplex = entityComplex.lower()

        collection = 'scBox'
        link = url_for('sc.box', id = self.id)
        entityComplex = self.entityComplex
        s_entityComplex = '{}'.format(self.as_dict())
        scEntityComplex().update(collection=collection, link = link, entityComplex = entityComplex, s_entityComplex = s_entityComplex)


# scTelephone
class scTelephone(db.Model):
    __tablename__ = 'sc_telephones'
    id = db.Column(db.Integer, primary_key=True, index=True)
    telephone_number = db.Column(db.String(20) ,index=True, unique=True, nullable=False)
    sc_contract_id = db.Column(db.Integer, db.ForeignKey('sc_contracts.id'))
    sc_ship_id = db.Column(db.Integer, db.ForeignKey('sc_ships.id'), nullable=True)
    locked = db.Column(db.Boolean, default=False)
    sc_aarenet_id = db.Column(db.Integer, db.ForeignKey('sc_aarenets.id'))

    sc_boxs = db.relationship("scBox", backref="sc_telephone", lazy="dynamic")
    entityComplex = db.Column(db.String(64000), index=True, default = None, nullable=True)

    def as_dict(self):
       return {c.name: getattr(self, c.name) for c in self.__table__.columns}
    
    def save_entityComplex(self):
        rec = self.as_dict()
        del rec['entityComplex']
        keys = []
        for key, value in rec.items():
            if isinstance(value, datetime):
                keys.append(key)
        for key in keys:
            del rec[key]
        entityComplex = " ".join(str(element) for element in rec.values())
        self.entityComplex = entityComplex.lower()

        collection = 'scTelephone'
        link = url_for('sc.telephone', id = self.id)
        entityComplex = self.entityComplex
        s_entityComplex = '{}'.format(self.as_dict())
        scEntityComplex().update(collection=collection, link = link, entityComplex = entityComplex, s_entityComplex = s_entityComplex)

class scAarenet(db.Model):
    __tablename__ = 'sc_aarenets'
    id = db.Column(db.Integer, primary_key=True, index=True)
    acc_account = db.Column(db.String(120) ,index=True, unique=True, nullable=False)
    # 'Routing Table', 'Pricelist'
    routing_table = db.Column(db.String(120))
    pricelist = db.Column(db.String(120))
    # Access 'Username'
    access_username = db.Column(db.String(120),index=True, nullable=False)
    # ['Account', 'Number', 
    # 'SubscriberAccess', 
    subscriber_access = db.Column(db.String(120))
    # 'Value max.', 
    value_max = db.Column(db.String(20))
    # 'Monthly Reset', 
    monthly_reset = db.Column(db.String(20))
    # 'Alarm Level', 
    alarm_level = db.Column(db.String(20))
    # 'Alarm Email', 
    alarm_email = db.Column(db.String(120))
    # 'Daily max.', 
    daily_max = db.Column(db.String(20))
    # 'Daily Reset', 
    daily_reset = db.Column(db.String(20))
    # 'OnNetMax', 
    onnet_max = db.Column(db.String(20))
    # 'OffNetMax']
    fffne_max = db.Column(db.String(20))

    sc_telephones = db.relationship("scTelephone", backref="sc_aarenet", lazy="dynamic")

    entityComplex = db.Column(db.String(64000), index=True, default = None, nullable=True)

    def as_dict(self):
       return {c.name: getattr(self, c.name) for c in self.__table__.columns}
    
    def save_entityComplex(self):
        rec = self.as_dict()
        del rec['entityComplex']
        keys = []
        for key, value in rec.items():
            if isinstance(value, datetime):
                keys.append(key)
        for key in keys:
            del rec[key]
        entityComplex = " ".join(str(element) for element in rec.values())
        self.entityComplex = entityComplex.lower()

        collection = 'scAarenet'
        if self.sc_telephones.count()>0:
            link = url_for('sc.telephone', id = self.sc_telephones[0].id)
            entityComplex = self.entityComplex
            s_entityComplex = '{}'.format(self.as_dict())
            scEntityComplex().update(collection=collection, link = link, entityComplex = entityComplex, s_entityComplex = s_entityComplex)

# scCdr
class scCdr(db.Model):
    __tablename__ = 'sc_cdrs'
    id = db.Column(db.Integer, primary_key=True, index=True)
    acc_number = db.Column(db.String(20),index=True,) #"Acc. Number" "0678900805"
    # "Acc. Account ID","Acc. Address ID","Acc. Tenant ID"
    acc_account_id = db.Column(db.String(120))
    acc_address_id = db.Column(db.String(120))
    acc_tenant_id = db.Column(db.String(120))
    call_start = db.Column(db.String(20)) #"Call Start (ms)","Call Start",
    call_start_ms = db.Column(db.String(20))
    call_end = db.Column(db.String(20))#"Call End (ms)","Call End"
    call_end_ms = db.Column(db.String(20))
    duration = db.Column(db.String(20)) #"Duration","Duration (second)"
    duration_ms = db.Column(db.String(20))
    dest_name = db.Column(db.String(20))# Dest. Name Dest. Number Dest. Type
    dest_number = db.Column(db.String(40))
    dest_type = db.Column(db.String(20)) 
    charge_account = db.Column(db.String(20)) # Charge Account Charge Tenant
    charge_tenant = db.Column(db.String(20))
    pricelist_id = db.Column(db.String(20)) # Pricelist ID Pricelist Table
    pricelist_table = db.Column(db.String(20))
    cdr_id = db.Column(db.Integer, index=True, unique=True) #Cdr ID
    sc_contract_id = db.Column(db.Integer, index=True, default=0)
    sc_telephone_id = db.Column(db.Integer, index=True, default=0)

# table 5. scMember
class scMember(db.Model):
    __tablename__ = 'sc_members'
    id = db.Column(db.Integer , primary_key=True)
    username = db.Column(db.String(64) ,index=True,unique=True)
    fullname = db.Column(db.String(100) ,index=True)
    note = db.Column(db.String(120),default='')
    email = db.Column(db.String(120) ,index=True,unique=True)
    password_hash = db.Column(db.String(128))
    confirmed = db.Column(db.Boolean, default=False)
    locked = db.Column(db.Boolean, default=False)
    ship_monitor = db.Column(db.Boolean, default=False)
    journey_monitor = db.Column(db.Boolean, default=False)


    sc_shipowners = db.relationship('scShipOwner', backref='scmember', lazy='dynamic')
    sc_captains = db.relationship('scCaptain', backref='scmember', lazy='dynamic')
    sc_contacts = db.relationship('scContact', backref="scmember", lazy="dynamic")
    sc_photos = db.relationship('scPhoto', backref="scmember", lazy="dynamic")
    sc_soss = db.relationship('scSOS', backref="scmember", lazy="dynamic")
    sc_members_ships = db.relationship('scMembersShips', backref="scmember", lazy="dynamic")
    sc_sosnotifies = db.relationship("scSosNotify", backref="scmember", lazy="dynamic")
    entityComplex = db.Column(db.String(64000), index=True, default = None, nullable=True)

    def as_dict(self):
       rec = {c.name: getattr(self, c.name) for c in self.__table__.columns}
       del rec['password_hash']
       return rec
    
    def save_entityComplex(self):
        rec = self.as_dict()
        del rec['entityComplex']
        keys = []
        for key, value in rec.items():
            if isinstance(value, datetime):
                keys.append(key)
        for key in keys:
            del rec[key]
        entityComplex = " ".join(str(element) for element in rec.values())
        self.entityComplex = entityComplex.lower()

        collection = 'scMember'
        link = url_for('sc.member', id = self.id)
        entityComplex = self.entityComplex
        s_entityComplex = '{}'.format(self.as_dict())
        scEntityComplex().update(collection=collection, link = link, entityComplex = entityComplex, s_entityComplex = s_entityComplex)


    def __repr__(self):
        return '<scMember {}>'.format(self.username)
    
    def getShips(self, isId = False):
        ids = []
        resp = []
    
        if self.sc_shipowners.count()>0:
            for item in self.sc_shipowners:
                for ship in item.sc_ships:
                    if ship.id not in ids:
                        ids.append(ship.id)
                        resp.append(ship)

        if self.sc_captains.count()>0:
            for item in self.sc_captains:
                for ship in item.sc_ships:
                    if ship.id not in ids:
                        ids.append(ship.id)
                        resp.append(ship)

        if self.sc_contacts.count()>0:
            for item in self.sc_contacts:
                if item.sc_ship:
                    ship = item.sc_ship
                    if ship.id not in ids:
                        ids.append(ship.id)
                        resp.append(ship)
                        
        if self.sc_members_ships.count()>0:
            for item in self.sc_members_ships:
                if item.sc_ship:
                    ship = item.sc_ship
                    if ship.id not in ids:
                        ids.append(ship.id)
                        resp.append(ship)
            pass
        if isId:
            return ids
        return resp   
            


    def getTelephones(self):
        ids = []
        telephones = []
        for sc_shipowner in self.sc_shipowners:
            for sc_contract in sc_shipowner.sc_contracts:
                for sc_telephone in sc_contract.sc_telephones:
                    if sc_telephone.id not in ids:
                        ids.append(sc_telephone.id)
                        telephones.append(sc_telephone)
                for sc_box in sc_contract.sc_boxs:
                    if sc_box.sc_telephone:
                        sc_telephone = sc_box.sc_telephone
                        if sc_telephone.id not in ids:
                            ids.append(sc_telephone.id)
                            telephones.append(sc_telephone)

            # for sc_ship in sc_shipowner.sc_ships:
            #     for sc_box in sc_ship.sc_boxs:
            #         if sc_box.sc_telephone:
            #             sc_telephone = sc_box.sc_telephone
            #             if sc_telephone.id not in ids:
            #                 ids.append(sc_telephone.id)
            #                 telephones.append(sc_telephone)

        for sc_ship in self.getShips():
            for sc_box in sc_ship.sc_boxs:
                if sc_box.sc_telephone:
                    sc_telephone = sc_box.sc_telephone
                    if sc_telephone.id not in ids:
                        ids.append(sc_telephone.id)
                        telephones.append(sc_telephone)
            for sc_telephone in sc_ship.sc_telephones:
                if sc_telephone.id not in ids:
                    ids.append(sc_telephone.id)
                    telephones.append(sc_telephone)

        for sc_captain in self.sc_captains:
            for sc_ship in sc_captain.sc_ships:
                for sc_box in sc_ship.sc_boxs:
                    if sc_box.sc_telephone:
                        sc_telephone = sc_box.sc_telephone
                        if sc_telephone.id not in ids:
                            ids.append(sc_telephone.id)
                            telephones.append(sc_telephone)
        return telephones

    def set_note(self, note):
        add_list = []
        new_ships = []
        if note is None or len(note) == 0:
            pass
        else:
            _ss = note.split(',')
            for _s in _ss:
                try:
                    _i = int(_s)
                    new_ships.append(_i)
                except:
                    pass
        old_ships = []
        _ids = scMembersShips.query.filter_by(member_id=self.id).all()
        for _id in _ids:
            old_ships.append(_id.ship_id)
            pass
        for id in old_ships:
            if id not in new_ships:
                scMembersShips.query.filter(scMembersShips.ship_id == id).delete()
                db.session.commit()
                # delete relations
                pass
        for id in new_ships:
            if id in old_ships:
                add_list.append(id)
                pass
            else:
                _ship = scShip.query.filter_by(id=id).first()
                if _ship:
                    o_new = scMembersShips()
                    o_new.member_id = self.id
                    o_new.ship_id = _ship.id
                    db.session.add(o_new)
                    db.session.commit()
                    add_list.append(id)
        self.note = ','.join(str(x) for x in add_list)
        return ','.join(str(x) for x in add_list)
        pass

    def set_password(self,password):
        self.password_hash = generate_password_hash(password)

    def check_password(self,password):
        if self.locked:
            return False
        return check_password_hash(self.password_hash , password)
    
    def getJsonData(self):
        return {"username" : self.username , 
                "fullname" : self.fullname , 
                "email" : self.email,
                "id": self.id
                }
    def generate_confirmation_token(self, expiration=3600):
        s = Serializer(app.config['SECRET_KEY'], expiration)
        return s.dumps({'confirm': self.id}).decode('utf-8')
    def confirm(self, token):
        s = Serializer(app.config['SECRET_KEY'])
        try:
            data = s.loads(token.encode('utf-8'))
        except:
            return False
        if data.get('confirm') != self.id:
            return False
        self.confirmed = True
        db.session.add(self)
        return True
    def get_reset_password_token(self, expires_in=600):
        return jwt.encode(
            {'reset_password': self.id, 'exp': time() + expires_in},
            app.config['SECRET_KEY'], algorithm='HS256').decode('utf-8')

    @staticmethod
    def verify_reset_password_token(token):
        try:
            id = jwt.decode(token, app.config['SECRET_KEY'],
                            algorithms=['HS256'])['reset_password']
        except:
            return
        return scMember.query.get(id)

class scMembersShips(db.Model):
    __tablename__ = 'sc_members_ships'
    id = db.Column(db.Integer, primary_key=True)
    member_id = db.Column(db.Integer, db.ForeignKey('sc_members.id'))
    ship_id = db.Column(db.Integer, db.ForeignKey('sc_ships.id'))

    def __repr__(self):
        return '<Message {}>'.format(self.body)

class scRatingPrefix(db.Model):
    __tablename__ = 'sc_rating_prefixs'
    id = db.Column(db.Integer , primary_key=True)
    # ['Destination', 'Prefix']
    destination = db.Column(db.String(120) ,index=True,unique=True)
    prefix = db.Column(db.String(120) ,index=True)

class scRatingNational(db.Model):
    __tablename__ = 'sc_rating_nationals'
    id = db.Column(db.Integer , primary_key=True)
    # 'Destination'
    destination = db.Column(db.String(120) ,index=True,unique=True)
    # 'Type'
    type = db.Column(db.String(20))
    # 'Timeband'
    timeband = db.Column(db.String(20))
    # 'Postrating'
    postrating = db.Column(db.String(20))
    # 'Peak (Minute)'
    peak_minute = db.Column(db.String(20))
    # 'Peak (Setup)'
    peak_setup = db.Column(db.String(20))
    # 'Off-Peak (Minute)'
    off_peak_minute = db.Column(db.String(20))
    # 'Off-Peak (Setup)'
    off_peak_setup = db.Column(db.String(20))
    # 'Night/Weekend (Minute)'
    night_ưeekend_minute = db.Column(db.String(20))
    # 'Night/Weekend (Setup)'
    night_weekend_setup = db.Column(db.String(20))

class scRatingInternational(db.Model):
    __tablename__ = 'sc_rating_internationals'
    id = db.Column(db.Integer , primary_key=True)
    # 'Destination'
    destination = db.Column(db.String(120) ,index=True,unique=True)
    # 'Type'
    type = db.Column(db.String(20))
    # 'Timeband'
    timeband = db.Column(db.String(20))
    # 'Postrating'
    postrating = db.Column(db.String(20))
    # 'Peak (Minute)'
    peak_minute = db.Column(db.String(20))
    # 'Peak (Setup)'
    peak_setup = db.Column(db.String(20))
    # 'Off-Peak (Minute)'
    off_peak_minute = db.Column(db.String(20))
    # 'Off-Peak (Setup)'
    off_peak_setup = db.Column(db.String(20))
    # 'Night/Weekend (Minute)'
    night_ưeekend_minute = db.Column(db.String(20))
    # 'Night/Weekend (Setup)'
    night_weekend_setup = db.Column(db.String(20))

class scVendor(db.Model):
    __tablename__ = 'sc_vendors'
    id = db.Column(db.Integer, primary_key=True, index=True)
    code = db.Column(db.String(50), unique=True, nullable=True)
    name = db.Column(db.String(50), nullable=False)
    address = db.Column(db.String(300), default="")
    phone = db.Column(db.String(15), default="")
    website = db.Column(db.String(50), default="")
    email = db.Column(db.String(50), default="")
    note = db.Column(db.String(2000), default='')
    sc_equipments = db.relationship('scEquipment', backref='sc_vendor', lazy='dynamic')
    @staticmethod
    def get_choice(no_choice = True):
        choices = [(g.id, g.name) for g in scVendor.query.all()]
        if no_choice:
            choices.insert(0,(-1,'No choice'))
        return choices
    
    sc_equipmentxs = db.relationship('scEquipmentX', backref='sc_vendor', lazy='dynamic')
    scRequestFormItems = db.relationship('scRequestFormItem', backref='sc_vendor', lazy='dynamic')

# loại vật tư
class scSupplyType(db.Model):
    __tablename__ = 'sc_supplies_type'
    id = db.Column(db.Integer, primary_key=True, index=True)
    code = db.Column(db.String(50), unique=True, nullable=True)
    name = db.Column(db.String(50), nullable=False)
    note = db.Column(db.String(2000), default='')
    @staticmethod
    def get_choice(no_choice = True):
        choices = [(g.id, g.code) for g in scSupplyType.query.all()]
        if no_choice:
            choices.insert(0,(-1,'No choice'))
        return choices
    sc_equipmentxs = db.relationship('scEquipmentX', backref='sc_supply_type', lazy='dynamic')

# đơn vị tính
class scCalculationUnit(db.Model):
    __tablename__ = 'sc_caculation_units'
    id = db.Column(db.Integer, primary_key=True, index=True)
    code = db.Column(db.String(50), unique=True, nullable=True)
    name = db.Column(db.String(50), nullable=False)
    note = db.Column(db.String(2000), default='')
    @staticmethod
    def get_choice(no_choice = True):
        choices = [(g.id, g.code) for g in scCalculationUnit.query.all()]
        if no_choice:
            choices.insert(0,(-1,'No choice'))
        return choices
    sc_equipmentxs = db.relationship('scEquipmentX', backref='sc_caculation_unit', lazy='dynamic')
    sc_requirement_form_items = db.relationship('scRequestFormItem', backref='sc_caculation_unit', lazy='dynamic')

class scUnit(db.Model):
    __tablename__ = 'sc_units'
    id = db.Column(db.Integer, primary_key=True, index=True)
    code = db.Column(db.String(50), unique=True, nullable=True)
    name = db.Column(db.String(50), nullable=False)
    address = db.Column(db.String(300), default="")
    phone = db.Column(db.String(15), default="")
    email = db.Column(db.String(50), default="")
    note = db.Column(db.String(2000), default='')
    @staticmethod
    def get_choice(no_choice = True):
        choices = [(g.id, g.name) for g in scUnit.query.all()]
        if no_choice:
            choices.insert(0,(-1,'No choice'))
        return choices
    sc_equipmentxs = db.relationship('scEquipmentX', backref='sc_unit', lazy='dynamic')
    sc_contacts = db.relationship('scContact', backref='sc_unit', lazy='dynamic')
    sc_request_forms = db.relationship('scRequestForm', backref='sc_unit', lazy='dynamic')
    scNotes = db.relationship('scNote', backref="sc_unit", lazy="dynamic")

class scWarehouse(db.Model):
    __tablename__ = 'sc_warehouses'
    id = db.Column(db.Integer, primary_key=True, index=True)
    code = db.Column(db.String(50), unique=True, nullable=True)
    name = db.Column(db.String(50), nullable=False)
    address = db.Column(db.String(300), default="")
    phone = db.Column(db.String(15), default="")
    email = db.Column(db.String(50), default="")
    note = db.Column(db.String(2000), default='')
    @staticmethod
    def get_choice(no_choice = True):
        choices = [(g.id, g.name) for g in scWarehouse.query.all()]
        if no_choice:
            choices.insert(0,(-1,'No choice'))
        return choices
    sc_equipmentxs = db.relationship('scEquipmentX', backref='sc_warehouse', lazy='dynamic')
    sc_request_forms = db.relationship('scRequestForm', backref='sc_warehouse', lazy='dynamic')
    scNotes = db.relationship('scNote', backref="sc_warehouse", lazy="dynamic")

class scProject(db.Model):
    __tablename__ = 'sc_projects'
    id = db.Column(db.Integer, primary_key=True, index=True)
    code = db.Column(db.String(50), unique=True, nullable=True)
    name = db.Column(db.String(50), nullable=False)
    return_enable = db.Column(db.Boolean, default=False)
    address = db.Column(db.String(300), default="")
    phone = db.Column(db.String(15), default="")
    email = db.Column(db.String(50), default="")
    note = db.Column(db.String(2000), default='')
    @staticmethod
    def get_choice(no_choice = True):
        choices = [(g.id, '[x] for rent! ' + g.name if g.return_enable else g.name) for g in scProject.query.all()]
        if no_choice:
            choices.insert(0,(-1,'No choice'))
        return choices
    sc_equipmentxs = db.relationship('scEquipmentX', backref='sc_project', lazy='dynamic')
    sc_request_forms = db.relationship('scRequestForm', backref='sc_project', lazy='dynamic')
    scNotes = db.relationship('scNote', backref="sc_project", lazy="dynamic")

class scEquipmentX(db.Model):
    __tablename__ = 'sc_equipmentxs'
    id = db.Column(db.Integer, primary_key=True, index=True)
    label = db.Column(db.String(256), unique=False, nullable=True)   
    pn_model = db.Column(db.String(256), unique=False, nullable=True)
    sn = db.Column(db.String(256), unique=False, nullable=True)
    sc_caculation_unit_id = db.Column(db.Integer, db.ForeignKey('sc_caculation_units.id'))
    quantity_input = db.Column(db.Integer, default = 0)
    quantity = db.Column(db.Integer, default = 0)
    stock_node = db.Column(db.String(256), unique=False, nullable=True)
    status = db.Column(db.String(256), unique=False, nullable=True)
    manufacture =  db.Column(db.String(256), unique=False, nullable=True)
    oc =  db.Column(db.String(256), unique=False, nullable=True)
    position =  db.Column(db.String(256), unique=False, nullable=True)
    rack =  db.Column(db.String(256), unique=False, nullable=True)
    manufacture_date = db.Column(db.String(256))
    warranty_startdate = db.Column(db.String(256))
    warranty_enddate = db.Column(db.String(256))
    sc_supply_type_id = db.Column(db.Integer, db.ForeignKey('sc_supplies_type.id'))
    sc_vendor_id = db.Column(db.Integer, db.ForeignKey('sc_vendors.id'))
    sc_unit_id = db.Column(db.Integer, db.ForeignKey('sc_units.id'))
    sc_project_id = db.Column(db.Integer, db.ForeignKey('sc_projects.id'))
    sc_contract_id = db.Column(db.Integer, db.ForeignKey('sc_contracts.id'))
    sc_warehouse_id = db.Column(db.Integer, db.ForeignKey('sc_warehouses.id'))
    sc_equipmentx_status_id = db.Column(db.Integer, db.ForeignKey('sc_equipmentx_statuses.id'))
    HScodeID = db.Column(db.Integer, db.ForeignKey('hs_codes.id'))
    note = db.Column(db.String(2000), default='')
    update_date           = db.Column(db.DateTime)
    sc_contact_id       = db.Column(db.Integer, db.ForeignKey('sc_contacts.id'))
    entityComplex = db.Column(db.String(64000), index=True, default = None, nullable=True)
    scEquipmentXscTopics = db.relationship('scEquipmentXscTopic', backref="sc_equipmentx", lazy="dynamic")
    scNotes = db.relationship('scNote', backref="sc_equipmentx", lazy="dynamic")
    scRequestFormItems = db.relationship('scRequestFormItem', backref="sc_equipmentx", lazy="dynamic")

    def as_dict(self):
    #    sc_caculation_unit_id
    #    sc_supply_type_id
    #    sc_vendor_id
    #    sc_unit_id
    #    sc_project_id
    #    sc_contract_id
    #    sc_equipmentx_status_id
        rec = {c.name: getattr(self, c.name) for c in self.__table__.columns}
        if self.sc_caculation_unit:
           rec['sc_caculation_unit'] = self.sc_caculation_unit.name
        if self.sc_supply_type:
           rec['sc_supply_type'] = self.sc_supply_type.name
        if self.sc_vendor:
           rec['sc_vendor'] = self.sc_vendor.name
        if self.sc_unit:
           rec['sc_unit'] = self.sc_unit.name
        if self.sc_project:
           rec['sc_project'] = self.sc_project.name
        if self.sc_contract:
           rec['sc_contract'] = self.sc_contract.code
        if self.sc_equipmentx_status:
           rec['sc_equipmentx_status'] = self.sc_equipmentx_status.name
        if self.sc_warehouse:
           rec['sc_warehouse'] = self.sc_warehouse.name
           
        return rec
    
    def save_entityComplex(self):
        rec = self.as_dict()
        del rec['entityComplex']
        keys = []
        for key, value in rec.items():
            if isinstance(value, datetime):
                keys.append(key)
        for key in keys:
            del rec[key]
        entityComplex = " ".join(str(element) for element in rec.values())
        self.entityComplex = entityComplex.lower()

        collection = 'scEquipmentX'
        link = url_for('sc.equipmentX', id = self.id)
        entityComplex = self.entityComplex
        s_entityComplex = '{}'.format(self.as_dict())
        scEntityComplex().update(collection=collection, link = link, entityComplex = entityComplex, s_entityComplex = s_entityComplex)
        

    @staticmethod
    def set_choices(form):
        if form.sc_caculation_unit_id.data ==-1:
            form.sc_caculation_unit_id.data = None
        if form.sc_vendor_id.data ==-1:
            form.sc_vendor_id.data = None
        if form.sc_unit_id.data ==-1:
            form.sc_unit_id.data = None
        if form.sc_project_id.data ==-1:
            form.sc_project_id.data = None
        if form.sc_contract_id.data ==-1:
            form.sc_contract_id.data = None
        if form.sc_warehouse_id.data ==-1:
            form.sc_warehouse_id.data = None
        if form.sc_equipmentx_status_id.data ==-1:
            form.sc_equipmentx_status_id.data = None
        if form.sc_supply_type_id.data ==-1:
            form.sc_supply_type_id.data = None
        if form.HScodeID.data ==-1:
            form.HScodeID.data = None
        if form.sc_contact_id.data ==-1:
            form.sc_contact_id.data = None
            
        return form
    @staticmethod
    def update_choices(form):
        form.sc_caculation_unit_id.choices = scCalculationUnit().get_choice()
        form.sc_vendor_id.choices = scVendor().get_choice()
        form.sc_unit_id.choices = scUnit().get_choice()
        form.sc_project_id.choices = scProject().get_choice()
        form.sc_contract_id.choices = scContract().get_choice()
        form.sc_warehouse_id.choices = scWarehouse().get_choice()
        form.sc_equipmentx_status_id.choices = scEquipmentXStatus().get_choice()
        form.sc_supply_type_id.choices = scSupplyType().get_choice()
        form.HScodeID.choices = HScode().get_choice()
        form.sc_contact_id.choices = scContact().get_choice()
        return form
    
    def get_choice(no_choice = True):
        choices = [(g.id, '{} [{}] {}'.format(g.label, g.pn_model, g.sn)) for g in scEquipmentX.query.all()]
        if no_choice:
            choices.insert(0,(-1,'No choice'))
        return choices

class scEquipmentXscTopic(db.Model):
    __tablename__ = 'sc_equipmentxs_sc_topics'
    id = db.Column(db.Integer, primary_key=True)
    sc_equipmentx_id = db.Column(db.Integer, db.ForeignKey('sc_equipmentxs.id'))
    sc_topic_id = db.Column(db.Integer, db.ForeignKey('sc_topics.id'))

    def __repr__(self):
        return '<Message {}>'.format(self.body)

class scEquipmentXStatus(db.Model):
    __tablename__ = 'sc_equipmentx_statuses'
    id = db.Column(db.Integer, primary_key=True, index=True)
    name = db.Column(db.String(256), unique=False, nullable=True)   
    note = db.Column(db.String(2000), default='')
    @staticmethod
    def get_choice(no_choice = True):
        choices = [(g.id, g.name) for g in scEquipmentXStatus.query.all()]
        if no_choice:
            choices.insert(0,(-1,'No choice'))
        return choices
    sc_equipmentxs = db.relationship('scEquipmentX', backref='sc_equipmentx_status', lazy='dynamic')
    scRequestFormItems = db.relationship('scRequestFormItem', backref='sc_equipmentx_status', lazy='dynamic')

class scRequestType(db.Model):
    __tablename__ = 'sc_request_types'
    id = db.Column(db.Integer, primary_key=True, index=True)
    name = db.Column(db.String(256), unique=False, nullable=True)   
    note = db.Column(db.String(2000), default='')
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    @staticmethod
    def get_choice(no_choice = True):
        choices = [(g.id, g.name) for g in scRequestType.query.all()]
        if no_choice:
            choices.insert(0,(-1,'No choice'))
        return choices
    
    sc_request_forms = db.relationship('scRequestForm', backref='sc_request_type', lazy='dynamic')
    scNotes = db.relationship('scNote', backref="sc_request_type", lazy="dynamic")

class scRequestForm(db.Model):
    __tablename__ = 'sc_request_forms'
    id = db.Column(db.Integer, primary_key=True, index=True)
    code = db.Column(db.String(20))
    request_date = db.Column(db.DateTime)
    note = db.Column(db.String(2000), default='')
    sc_contact_id = db.Column(db.Integer, db.ForeignKey('sc_contacts.id'))
    sc_request_type_id = db.Column(db.Integer, db.ForeignKey('sc_request_types.id'))
    sc_unit_id = db.Column(db.Integer, db.ForeignKey('sc_units.id'))
    sc_project_id = db.Column(db.Integer, db.ForeignKey('sc_projects.id'))
    sc_contract_id = db.Column(db.Integer, db.ForeignKey('sc_contracts.id'))
    sc_warehouse_id = db.Column(db.Integer, db.ForeignKey('sc_warehouses.id'))
    UserID  = db.Column(db.Integer, db.ForeignKey('users.id'), index=True, default = None)
    state = db.Column(db.Integer, default=1, index=True)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    entityComplex = db.Column(db.String(64000), index=True, default = None, nullable=True)
    def as_dict(self):
        rec = {c.name: getattr(self, c.name) for c in self.__table__.columns}
        if self.sc_request_type:
           rec['sc_request_type'] = self.sc_request_type.name
        if self.sc_unit:
           rec['sc_unit'] = self.sc_unit.name
        if self.sc_project:
           rec['sc_project'] = self.sc_project.name
        if self.sc_contract:
           rec['sc_contract'] = self.sc_contract.code
        if self.sc_warehouse:
           rec['sc_warehouse'] = self.sc_warehouse.name
        rec['sc_item'] = []
        for i_item in self.sc_request_form_items:
            rec['sc_item'].append('{} {} {} {}'.format(i_item.id, i_item.label, i_item.pn_model, i_item.sn))
        return rec
    def save_entityComplex(self):
        rec = self.as_dict()
        del rec['entityComplex']
        keys = []
        for key, value in rec.items():
            if isinstance(value, datetime):
                keys.append(key)
        for key in keys:
            del rec[key]
        entityComplex = " ".join(str(element) for element in rec.values())
        self.entityComplex = entityComplex.lower()

        collection = 'scRequestForm'
        link = url_for('sc.requestform', id = self.id)
        entityComplex = self.entityComplex
        s_entityComplex = '{}'.format(self.as_dict())
        scEntityComplex().update(collection=collection, link = link, entityComplex = entityComplex, s_entityComplex = s_entityComplex)
    
    def get_state(self):
        from libs.oStates import CR_Status
        return CR_Status(self.state).name 
    
    def can_go(self):
        from libs.oStates import CR_Status
        state = CR_Status(self.state).name 
        if state in ['closed','archived','rejected']: 
            return False
        else:
            return True
    def arrow(self):
        from libs.oStates import CR_Status
        return CR_Status(self.state).arrow()
    def to_close(self, item_id = None):
        if item_id is None:
            print('islock None 1')
            for item in self.sc_request_form_items:
                if self.sc_request_type_id ==1:
                    print('islock None 11')
                    if item.sc_warehouse_inout_code_id:
                        print('islock None 12')
                        if not item.scWarehouseInOutcode.islock:
                            item.scWarehouseInOutcode.islock == True
                            try:
                                db.session.commit()
                            except:
                                db.session.rollback()
                            if item.sc_equipmentx:
                                eq = item.sc_equipmentx
                                eq.quantity = eq.quantity -item.quantity
                                try:
                                    db.session.commit()
                                except:
                                    db.session.rollback()
                        else:
                            pass
                    else:
                        print('islock None 13')
                        item.quantity_failure = item.quantity
                        item.quantity = 0
                        try:
                            db.session.commit()
                        except:
                            db.session.rollback()
                if self.sc_request_type_id ==2:
                    print('islock None 21')
                    if item.sc_warehouse_inout_code_id:
                        print('islock None 22')
                        if not item.scWarehouseInOutcode.islock:
                            item.scWarehouseInOutcode.islock == True
                            try:
                                db.session.commit()
                            except:
                                db.session.rollback()
                            rec = item.as_dict()
                            del rec['id']
                            eq = scEquipmentX()
                            params = [c.name for c in eq.__table__.columns]
                            keys = []
                            for key, value in rec.items():
                                if key not in params:
                                    keys.append(key)
                            for key in keys:
                                del rec[key]
                            new_eq = scEquipmentX(**rec)
                            try:
                                new_eq.sc_warehouse_id = self.sc_warehouse_id
                                new_eq.sc_contact_id = self.sc_contact_id
                                new_eq.sc_unit_id = self.sc_unit_id
                                new_eq.update_date = self.request_date
                                new_eq.quantity_input = item.quantity
                                db.session.add(new_eq)
                                db.session.commit()
                                print('add one {}'.format(new_eq.id))
                                item.sc_equipmentx_id = new_eq.id
                                db.session.commit()
                            except:
                                db.session.rollback()
                    else:
                        print('islock None 23')
                        item.quantity_failure = item.quantity
                        item.quantity = 0
                        try:
                            db.session.commit()
                        except:
                            db.session.rollback()
        else:
            for item in self.sc_request_form_items:
                print('islock1')
                if self.sc_request_type_id ==1:
                    print('islock11')
                    if item.sc_warehouse_inout_code_id==item_id:
                        print('islock12')
                        if item.sc_equipmentx:
                            print('islock13')
                            eq = item.sc_equipmentx
                            eq.quantity = eq.quantity -item.quantity
                            try:
                                db.session.commit()
                            except:
                                db.session.rollback()
                if self.sc_request_type_id ==2:
                    print('islock21')
                    if item.sc_warehouse_inout_code_id==item_id:
                        print('islock22')
                        rec = item.as_dict()
                        del rec['id']
                        eq = scEquipmentX()
                        params = [c.name for c in eq.__table__.columns]
                        keys = []
                        for key, value in rec.items():
                            if key not in params:
                                keys.append(key)
                        for key in keys:
                            del rec[key]
                        new_eq = scEquipmentX(**rec)
                        try:
                            new_eq.sc_warehouse_id = self.sc_warehouse_id
                            new_eq.sc_contact_id = self.sc_contact_id
                            new_eq.sc_unit_id = self.sc_unit_id
                            new_eq.update_date = self.request_date
                            new_eq.quantity_input = item.quantity
                            db.session.add(new_eq)
                            db.session.commit()
                            print('add one {}'.format(new_eq.id))
                            item.sc_equipmentx_id = new_eq.id
                            db.session.commit()
                        except:
                            db.session.rollback()
            pass


    @staticmethod
    def get_choice(no_choice = True, can_go = False):
        if can_go:
            choices = [(g.id, g.name) for g in scRequestForm.query.filter(scRequestForm.state<5).all()]
        else:
            choices = [(g.id, g.name) for g in scRequestForm.query.all()]
        if no_choice:
            choices.insert(0,(-1,'No choice'))
        return choices
    @staticmethod
    def get_status_line():
        from libs.oStates import CR_Status
        resp = []
        resp_in = {}
        resp_out = {}
        for i in CR_Status:
            resp_in[i.value] = 0
            resp_out[i.value] = 0
        rqs = scRequestForm.query.all()
        for rq in rqs:
            if rq.sc_request_type_id ==1:
                resp_out[rq.state] += 1
                pass
            if rq.sc_request_type_id ==2:
                resp_in[rq.state] += 1
        resp.append('<span class="badge badge-pill badge-info">IN/OUT {}/{}</span>'.format(sum(resp_in.values()),sum(resp_out.values())))
        for i in CR_Status:
            resp.append('<span class="badge badge-pill badge-info">{} {}/{}</span>'.format(i.name, resp_in[i.value], resp_out[i.value]))
        _s = '<span style="font-size:12px;color:blue;">&rarr;</span>'.join(resp)
        return _s
        
    
    def get_items(self, id = None):
        # items = db.session.query(scSOS).filter(and_(scSOS.sc_ship_id == int(ship_id), scSOS.enable==True)).all()
        choices = [(g.id, 'id: {} description: {} pn_model: {} quantity: {}'.format(g.id, g.description, g.pn_model , g.quantity)) for g in self.sc_request_form_items.filter_by(sc_warehouse_inout_code_id = None).all()]
        return choices
    def get_added_items(self, sc_warehouse_inout_code_id = None):
        choices = [(g.id, 'id: {} description: {} pn_model: {} quantity: {}'.format(g.id, g.description, g.pn_model , g.quantity)) for g in self.sc_request_form_items.filter_by(sc_warehouse_inout_code_id = sc_warehouse_inout_code_id).all()]
        return choices
        pass
    
    @staticmethod
    def set_choices(form):
        if form.sc_contact_id.data ==-1:
            form.sc_contact_id.data = None
        if form.sc_request_type_id.data ==-1:
            form.sc_request_type_id.data = None
        if form.sc_unit_id.data ==-1:
            form.sc_unit_id.data = None
        if form.sc_project_id.data ==-1:
            form.sc_project_id.data = None
        if form.sc_contract_id.data ==-1:
            form.sc_contract_id.data = None
        if form.sc_warehouse_id.data ==-1:
            form.sc_warehouse_id.data = None
            
        return form
    @staticmethod
    def update_choices(form):
        form.sc_contact_id.choices = scContact().get_choice(no_choice=False)
        form.sc_request_type_id.choices = scRequestType().get_choice(no_choice=False)
        form.sc_unit_id.choices = scUnit().get_choice()
        form.sc_project_id.choices = scProject().get_choice()
        form.sc_contract_id.choices = scContract().get_choice()
        form.sc_warehouse_id.choices = scWarehouse().get_choice(no_choice=False)
        return form
    sc_request_form_items = db.relationship('scRequestFormItem', backref='scRequestForm', lazy='dynamic')
    sc_warehouse_inout_codes = db.relationship('scWarehouseInOutcode', backref='scRequestForm', lazy='dynamic')
    
class scWarehouseInOutcode(db.Model):
    __tablename__ = 'sc_warehouse_inout_codes'
    id                      = db.Column(db.Integer, primary_key=True, index=True)
    code                    = db.Column(db.String(256), unique=True, nullable=True)   
    update_date             = db.Column(db.DateTime)
    islock                  = db.Column(db.Boolean, default=False)
    sc_request_form_id      = db.Column(db.Integer, db.ForeignKey('sc_request_forms.id'))
    note                    = db.Column(db.String(2000), default='')
    timestamp               = db.Column(db.DateTime, default=datetime.utcnow)
    @staticmethod
    def get_choice(no_choice = True, sc_request_form_id= 0):
        choices = [(g.id, g.code) for g in scWarehouseInOutcode.query.filter_by(sc_request_form_id = sc_request_form_id).all()]
        if no_choice:
            choices.insert(0,(-1,'No choice'))
        return choices
    sc_request_form_items = db.relationship('scRequestFormItem', backref='scWarehouseInOutcode', lazy='dynamic')

class scRequestFormItem(db.Model):
    __tablename__ = 'sc_request_form_items'
    id                          = db.Column(db.Integer, primary_key=True, index=True)
    request_date                = db.Column(db.DateTime)
    return_date                 = db.Column(db.DateTime)
    return_enable               = db.Column(db.Boolean, default=False)
    returned                    = db.Column(db.Boolean, default=False)
    returned_date               = db.Column(db.DateTime)
    description                 = db.Column(db.String(2000), default='')
    sc_request_form_id          = db.Column(db.Integer, db.ForeignKey('sc_request_forms.id'))
    sc_equipmentx_id            = db.Column(db.Integer, db.ForeignKey('sc_equipmentxs.id'))
    label                       = db.Column(db.String(256), unique=False, nullable=True)   
    pn_model                    = db.Column(db.String(256), unique=False, nullable=True)
    sn                          = db.Column(db.String(256), unique=False, nullable=True)
    manufacture                 = db.Column(db.String(256), unique=False, nullable=True)
    oc                          = db.Column(db.String(256), unique=False, nullable=True)
    sc_caculation_unit_id       = db.Column(db.Integer, db.ForeignKey('sc_caculation_units.id'))
    quantity                    = db.Column(db.Integer, default = 0)
    quantity_failure            = db.Column(db.Integer, default = 0)
    quantity_return             = db.Column(db.Integer, default = 0)
    code_return                 = db.Column(db.String(128), default='')
    sc_vendor_id                = db.Column(db.Integer, db.ForeignKey('sc_vendors.id'))
    sc_equipmentx_status_id     = db.Column(db.Integer, db.ForeignKey('sc_equipmentx_statuses.id'))
    sc_warehouse_inout_code_id  = db.Column(db.Integer, db.ForeignKey('sc_warehouse_inout_codes.id'))
    position                    = db.Column(db.String(256), unique=False, nullable=True)
    rack                        = db.Column(db.String(256), unique=False, nullable=True)
    note                        = db.Column(db.String(2000), default='')
    timestamp                   = db.Column(db.DateTime, default=datetime.utcnow)
    def as_dict(self):
        rec = {c.name: getattr(self, c.name) for c in self.__table__.columns}
        return rec

    @staticmethod
    def set_choices(form):
        if 'sc_caculation_unit_id' in form:
            if form.sc_caculation_unit_id.data ==-1:
                form.sc_caculation_unit_id.data = None
        if form.request_date.data =='':
            form.request_date.data = None
        if 'sc_vendor_id' in form:
            if form.sc_vendor_id.data ==-1:
                form.sc_vendor_id.data = None
        if 'sc_equipmentx_status_id' in form:
            if form.sc_equipmentx_status_id.data ==-1:
                form.sc_equipmentx_status_id.data = None
        if 'sc_warehouse_inout_code_id' in form:
            if form.sc_warehouse_inout_code_id.data ==-1:
                form.sc_warehouse_inout_code_id.data = None
        if 'sc_equipmentx_id' in form:
            if form.sc_equipmentx_id.data ==-1:
                form.sc_equipmentx_id.data = None
        if 'sc_caculation_unit_id' in form:
            if form.sc_caculation_unit_id.data ==-1:
                form.sc_caculation_unit_id.data = None
        return form
    @staticmethod
    def update_choices(form, sc_request_form_id =0):
        if 'sc_caculation_unit_id' in form:
            form.sc_caculation_unit_id.choices = scCalculationUnit().get_choice(no_choice=False)
        if 'sc_vendor_id' in form:
            form.sc_vendor_id.choices = scVendor().get_choice()
        if 'sc_equipmentx_status_id' in form:
            form.sc_equipmentx_status_id.choices = scEquipmentXStatus().get_choice(no_choice=False)
        if 'sc_warehouse_inout_code_id' in form:
            form.sc_warehouse_inout_code_id.choices = scWarehouseInOutcode().get_choice(sc_request_form_id=sc_request_form_id)
        if 'sc_equipmentx_id' in form:
            rc = scRequestForm.query.filter_by(id = sc_request_form_id).first()
            choices = [(g.id, 'available: {} {} - {} [{}] sn: {}'.format(g.quantity, g.sc_caculation_unit.code, g.label, g.pn_model, g.sn)) for g in scEquipmentX.query.filter(and_(scEquipmentX.sc_warehouse_id== rc.sc_warehouse.id,scEquipmentX.quantity>0)).all()]
            
            form.sc_equipmentx_id.choices = choices

        return form
    sc_notes = db.relationship('scNote', backref="sc_request_form_item", lazy="dynamic")

class scNote(db.Model):
    __tablename__   = 'sc_notes'
    id                      = db.Column(db.Integer, primary_key=True, index=True)
    note                    = db.Column(db.String(2000), index=True)
    note_date               = db.Column(db.DateTime)
    sc_equipmentx_id        = db.Column(db.Integer, db.ForeignKey('sc_equipmentxs.id'))
    sc_contact_id           = db.Column(db.Integer, db.ForeignKey('sc_contacts.id'))
    sc_unit_id              = db.Column(db.Integer, db.ForeignKey('sc_units.id'))
    sc_request_type_id      = db.Column(db.Integer, db.ForeignKey('sc_request_types.id'))
    sc_project_id           = db.Column(db.Integer, db.ForeignKey('sc_projects.id'))
    sc_warehouse_id         = db.Column(db.Integer, db.ForeignKey('sc_warehouses.id'))
    sc_request_form_item_id = db.Column(db.Integer, db.ForeignKey('sc_request_form_items.id'))
    state                   = db.Column(db.Integer, default=1, index=True)
    UserID                  = db.Column(db.Integer, db.ForeignKey('users.id'), index=True, default = None)
    timestamp               = db.Column(db.DateTime, default=datetime.utcnow)
    entityComplex           = db.Column(db.String(64000), index=True, default = None, nullable=True)
    
    # sc_request_form_items = db.relationship('scRequestFormItem', backref='sc_note', lazy='dynamic')
    
    def as_dict(self):
       return {c.name: getattr(self, c.name) for c in self.__table__.columns}
    
    def save_entityComplex(self):
        rec = self.as_dict()
        del rec['entityComplex']
        del rec['timestamp']
        del rec['note_date']
        entityComplex = " ".join(str(element) for element in rec.values())
        self.entityComplex = entityComplex.lower()

        collection = 'scNote'
        if self.sc_equipmentx:
            pars = '0/{}/{}'.format(self.sc_equipmentx.id,self.id)
        elif self.sc_request_form_item:
            pars = '1/{}/{}'.format(self.sc_request_form_item.id,self.id)
        link = url_for('sc.note', pars = pars)
        entityComplex = self.entityComplex
        s_entityComplex = '{}'.format(self.as_dict())
        scEntityComplex().update(collection=collection, link = link, entityComplex = entityComplex, s_entityComplex = s_entityComplex)


    @staticmethod
    def set_choices(form):
        if form.sc_contact_id.data ==-1:
            form.sc_contact_id.data = None
        if form.sc_unit_id.data ==-1:
            form.sc_unit_id.data = None
        if form.sc_request_type_id.data ==-1:
            form.sc_request_type_id.data = None
        if form.sc_project_id.data ==-1:
            form.sc_project_id.data = None
        if form.sc_warehouse_id.data ==-1:
            form.sc_warehouse_id.data = None
            
        return form
    @staticmethod
    def update_choices(form):
        form.sc_contact_id.choices = scContact().get_choice()
        form.sc_unit_id.choices = scUnit().get_choice()
        form.sc_request_type_id.choices = scRequestType().get_choice()
        form.sc_project_id.choices = scProject().get_choice()
        form.sc_warehouse_id.choices = scWarehouse().get_choice()
        return form
        
    def __repr__(self):
        return '<sc_notes {}>'.format(self.id)


class HScode(db.Model):
    __tablename__ = 'hs_codes'
    id = db.Column(db.Integer, primary_key=True)
    code = db.Column(db.String(32), unique=True, nullable=True)   
    tieng_viet = db.Column(db.String(1024))   
    english = db.Column(db.String(1024))   
    enable = db.Column(db.Boolean, default=True)
    sc_equipmentxs = db.relationship('scEquipmentX', backref='HScode', lazy='dynamic')
    @staticmethod
    def get_choice(no_choice = True):
        choices = [(g.id, g.code + ' ' +g.tieng_viet) for g in HScode.query.filter_by(enable = True).all()]
        if no_choice:
            choices.insert(0,(-1,'No choice'))
        return choices

    def __repr__(self):
        return '<scHScode {}>'.format(self.body)

class scKingsat(db.Model):
    __tablename__ = 'sc_kingsats'
    id = db.Column(db.Integer, primary_key=True, index=True)
    u32_DrvID = db.Column(db.String(50), unique=False, nullable=False,  index=True)
    s32_modemsn = db.Column(db.String(50), nullable=True)
    name = db.Column(db.String(50), unique=False, nullable=False, index=True)
    vessel_name = db.Column(db.String(50), unique=False, nullable=False, index=True)
    imo = db.Column(db.String(50), unique=False, nullable=True,  index=True)
    mmsi = db.Column(db.String(50), unique=False, nullable=False, index=True)
    callsign = db.Column(db.String(50), unique=False, nullable=True)
    acusn = db.Column(db.String(50), unique=False, nullable=True)
    modemsn = db.Column(db.String(50), unique=False, nullable=True)
    antennasn = db.Column(db.String(50), unique=False, nullable=True)
    note = db.Column(db.String(2000), default='')
    status = db.Column(db.Integer, default=0, index=True)  # 0=manual off, 1=manual on, 2=auto
    entityComplex = db.Column(db.String(64000), index=True, default = None, nullable=True)

    def as_dict(self):
       return {c.name: getattr(self, c.name) for c in self.__table__.columns}
    
    def save_entityComplex(self):
        rec = self.as_dict()
        del rec['entityComplex']
        keys = []
        for key, value in rec.items():
            if isinstance(value, datetime):
                keys.append(key)
        for key in keys:
            del rec[key]
        entityComplex = " ".join(str(element) for element in rec.values())
        self.entityComplex = entityComplex.lower()
        collection = 'scKingsat'
        link = url_for('sc.kingsat', id = self.id)
        entityComplex = self.entityComplex
        s_entityComplex = '{}'.format(self.as_dict())
        scEntityComplex().update(collection=collection, link = link, entityComplex = entityComplex, s_entityComplex = s_entityComplex)
    
    def getShips(self):
        resp = []
        item = scShip.query.filter(scShip.mmsi == self.mmsi).first()
        if item:
            resp.append(item)
        return resp

    def getAntennaStatus(self):
        """
        Get the antenna status for this Kingsat device
        Returns: dict with status information
        """
        resp = {
            'status': 0,  # 0=red (off), 1=blue (on)
            'status_text': 'Offline',
            'last_update': 'Never',
            'note': ''
        }
        
        # Check manual status override first
        if self.status == 0:  # Manual OFF
            resp['status'] = 0
            resp['status_text'] = 'Manual OFF'
            resp['note'] = 'Status manually set to OFF'
            return resp
        elif self.status == 1:  # Manual ON
            resp['status'] = 1
            resp['status_text'] = 'Manual ON'
            resp['note'] = 'Status manually set to ON'
            return resp
        # else status == 2 (auto) - continue with automatic detection
        
        # Check if we have any ships associated with this MMSI
        ships = self.getShips()
        if ships:
            ship = ships[0]
            ship_info = ship.getLastInfor()
            resp['status'] = ship_info.get('status', 0)
            resp['last_update'] = ship_info.get('lastupdate', 'Never')
            
            if resp['status'] == 1:
                resp['status_text'] = 'Online'
                resp['note'] = 'Antenna is transmitting data'
            else:
                resp['status_text'] = 'Offline'
                resp['note'] = 'No recent data transmission'
        else:
            # No ship found - this is a new Kingsat record
            resp['status'] = 0
            resp['status_text'] = 'New Record'
            resp['note'] = 'Kingsat record created, waiting for ship association and data'
        
        return resp


# ----------------------------------------------------------------------------------------------------|
#  for example
# ----------------------------------------------------------------------------------------------------|

class scEmpty(db.Model):
    __tablename__ = 'sc_empty'
    id = db.Column(db.Integer, primary_key=True, index=True)
    field1 = db.Column(db.String(50))
    field2 = db.Column(db.String(50))
    
