from flask import Blueprint, render_template, flash, redirect, url_for, request, send_file, send_from_directory, session, Response, make_response
from flask_login import current_user, login_user
from flask_login import login_required
#  for quick build seacpm app
from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, BooleanField, SubmitField, TextAreaField, SelectField, DateTimeField, DateField, FloatField
from wtforms.validators import ValidationError, DataRequired, Email, EqualTo, Length, Regexp
from flask_wtf.file import FileField, FileAllowed, FileRequired
from itsdangerous import TimedJSONWebSignatureSerializer as Serializer
from jinja2 import Template
from datetime import datetime, timedelta
# end 

import os
from pathlib import Path
from app import app, db
from app.models import User, scSOS
from app.models import scMember
from seacomA import send_sos_email
# from app.models import scSOS
# from app.api_urls import action
ALLOWED_EXTENSIONS = ['txt', 'pdf', 'png', 'jpg', 'jpeg', 'gif']
def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# from wtforms_sqlalchemy.orm import model_form
from flask_paginate import Pagination, get_page_args

root_save_path = ''
try:
    root_save_path = os.path.abspath(os.path.dirname(__file__))
    root_save_path = Path(root_save_path).parent
except:
    root_save_path = os.getcwd()

from flask import jsonify

cookies_name = 'seacomcam_token'

seacomcam_blueprint = Blueprint('seacomcam', __name__,)

@seacomcam_blueprint.route('/')
def index():
    resp = {
        'resp': 'seacom cloudCamera'
    }
    return jsonify(resp)

camMember = None

@login_required
@seacomcam_blueprint.route('/token_generator', methods=['GET', 'POST'])
def token_generator():
    token = ''
    id = -1
    data = request.values
    msg = []
    if "username" in data:
        member = scMember.query.filter_by(username=data['username']).first()
    # print(member.username)
        if member is not None:
            id = member.id
            expiration = 60*60*24*7
            # expiration = 60
            s = Serializer(app.config['SECRET_KEY'], expiration)
            token = s.dumps({'confirm': int(member.id)}).decode('utf-8')
        else:
            token = 'Error: {} not a member'.format(data['username'])
    headers = request.headers
    if 'Authorization' in headers:
        msg = []
        if "id" not in headers:
            return jsonify(msg)
        bearer = headers.get('Authorization')    # Bearer YourTokenHere
        token = bearer.split()[1]  # YourTokenHere
        id = headers['id']
        try:
            s = Serializer(app.config['SECRET_KEY'])
            data = s.loads(token.encode('utf-8'))
            if int(data.get('confirm')) != int(id):
                msg = []
                return jsonify(msg)
            else:
                expiration = 60*60*24*7
                s = Serializer(app.config['SECRET_KEY'], expiration)
                token = s.dumps({'confirm': int(id)}).decode('utf-8')
                msg = [
                    {
                        "id":int(id),
                        "token":token
                    }
                ]
                return jsonify(msg)
                pass
        except:
            msg = []
            return jsonify(msg)
    class TokenGeneratorForm(FlaskForm):
        username = StringField('Member username', validators=[DataRequired()])
        submit = SubmitField('Submit')
    return render_template('cam_token_generator.html', form=TokenGeneratorForm(), id = id, token = token, caption = 'Token Generator')

# -------------------------------------------------------------------------------
# sc Ship
# -------------------------------------------------------------------------------
_url_map_openstreetmap = 'https://tile.openstreetmap.org/'
# _url_map_arcgisonline = 'https://server.arcgisonline.com/ArcGIS/rest/services/Ocean_Basemap/MapServer/tile/'
import urllib.parse
_urls = urllib.parse.urlsplit(_url_map_openstreetmap)
url_map_openstreetmap = _urls.scheme+'://'+_urls.netloc
_map_str = """
        <script src="{{leafletjs}}"></script>
        <script>
    var OpenStreetMap = L.tileLayer('"""+url_map_openstreetmap+"""/{z}/{x}/{y}.png', {attribution: '&copy; oMap teams'});
	var map = L.map('map', {
		center: [{{center_lt}},{{center_lg}}],
		zoom: 5,
		layers: [OpenStreetMap]
	});
	var baseLayers = {
		"OpenStreetMap": OpenStreetMap
	};
	L.control.layers(baseLayers).addTo(map);
        {{sc_js }}
        </script>
    """
# @login_required
@seacomcam_blueprint.route('/ship/<int:id>', methods=['GET', 'POST'])
def ship(id):
    member = check_token()
    print(member)
    if member['nothing'] is not None:
        return member['nothing']
    if member['username'] is None:
        message = 'Don not have access right. Please contact your assistance{}!'.format(request.get_json)
        return redirect(url_for('seacomcam.ships'))
        # return render_template('nothing.html', caption='Error', message = message)

    ships = member['member'].getShips(isId = True)
    if id not in ships:
        return redirect(url_for('seacomcam.ships'))

    from app.models import scShip
    class xEmpty(scShip):
        pass

    i_id = int(id)
    o_current = xEmpty()
    if int(i_id) == 0:
        return redirect(url_for('seacomcam.ships'))
    if int(i_id) != 0:
        o_current = xEmpty.query.filter_by(id=id).first()
    _template = Template(_map_str)
    leafletjs = url_for('static', filename='leaflet/leaflet.js')
    center_lt = 16.7806659
    center_lg = 108.9448516
    sc_js = ''
    item = o_current
    LastInfor = o_current.getLastInfor()
    if 'items' in LastInfor and len(LastInfor['items'])>0:
        for _item in LastInfor['items']:
            ship_name = _item['company']+':'+item.ship_name+'/'+str(_item['mmsi'])
            if _item['type'] == 'gnss':
                print(_item)
                center_lt = _item['lat']
                center_lg = _item['lon']
                sc_js += '''
                    var lt = String({});
                    var lg = String({});
                    var vessel_{}_{} = L.marker([parseFloat(lt), parseFloat(lg)]).addTo(map).bindPopup("<b>Infor: {}</b><br/>{}<br/>EW: {}<br/>NS: {}<br/>cog: {}<br/>spd: {}<br/>date: {}<br/>time: {}");
                '''.format(_item['lat'], _item['lon'], _item['mmsi'],_item['mmsi'],ship_name, _item['EW'],_item['NS'], _item['cog'], _item['spd'], _item['lon'], _item['date'], _item['time'])
                pass
    sc_scripts = _template.render(leafletjs = leafletjs, center_lt = center_lt, center_lg=center_lg, sc_js= sc_js)
    resp = make_response(render_template('cam_ship.html', back_url = url_for('seacomcam.ships'), caption = 'Seacom cloudCamera ' + str(o_current.ship_name), o_item= o_current ,sc_scripts=sc_scripts))
    if member['is_anonymous']:
        expire_date = datetime.now()
        expire_date = expire_date + timedelta(days=90)
        resp.set_cookie(cookies_name, '{}_{}'.format(member['id'],member['token']))
    return resp 
    # return render_template('cam_ship.html', back_url = url_for('seacomcam.ships'), caption = 'Seacom cloudCamera ' + str(o_current.ship_name), o_item= o_current ,sc_scripts=sc_scripts)

#lannh modified
# @login_required
@seacomcam_blueprint.route('/ship/<int:id>', methods=['GET', 'POST'])
def ship2(id):
    member = check_token()
    print(member)
    if member['nothing'] is not None:
        return member['nothing']
    if member['username'] is None:
        message = 'Don not have access right. Please contact your assistance{}!'.format(request.get_json)
        return redirect(url_for('seacomcam.ship2s'))

    ships = member['member'].getShips(isId=True)
    if id not in ships:
        return redirect(url_for('seacomcam.ship2s'))


    #add this new POST handling section##################################################
    if  request.method == 'POST':
        try:
            if request.json.get('action') == 'trigger_sos':
                ship = scShip.query.get_or_404(id)
                #create new sos record
                sos = scSOS()
                sos.sc_ship_id = ship.id
                # sos.ship_id = ship.id
                # db.session.add(sos)

                #get coordinates from lastInfo
                LastInfo = ship.getLastInfo()
                if 'item' in LastInfo and len(LastInfo['item']) > 0:
                    for item in LastInfo['item']:
                        sos.latitude = item['lat']
                        sos.longitude = item['lon']
                        break
            now = datetime.now()
            sos.yyyymmdd = now.strftime("%Y%m%d")
            sos.hhmmss = now.strftime("%H%M%S")
            sos.enable = True

            db.session.add(sos)
            db.session.commit()

            send_sos_email(sos)

            return jsonify({'status': 'success', 'message': 'SOS triggered successfully'})
        except Exception as e:
            db.session.rollback()
            return jsonify({'status': 'error', 'message': str(e)}), 500
                

    from app.models import scShip

    class xEmpty(scShip):
        pass

    i_id = int(id)
    o_current = xEmpty()
    if int(i_id) == 0:
        return redirect(url_for('seacomcam.ship2s'))
    if int(i_id) != 0:
        o_current = xEmpty.query.filter_by(id=id).first()
    
    _template = Template(_map_str)
    leafletjs = url_for('static', filename='leaflet/leaflet.js')
    center_lt = 16.7806659
    center_lg = 108.9448516
    sc_js = ''
    item = o_current
    LastInfor = o_current.getLastInfor()
    
    if 'items' in LastInfor and len(LastInfor['items']) > 0:
        # Sort items by the 'order' attribute if it exists
        LastInfor['items'] = sorted(LastInfor['items'], key=lambda x: x.get('order', 0))
        
        for _item in LastInfor['items']:
            ship_name = _item['company'] + ':' + item.ship_name + '/' + str(_item['mmsi'])
            if _item['type'] == 'gnss':
                print(_item)
                center_lt = _item['lat']
                center_lg = _item['lon']
                sc_js += '''
                    var lt = String({});
                    var lg = String({});
                    var vessel_{}_{} = L.marker([parseFloat(lt), parseFloat(lg)]).addTo(map).bindPopup("<b>Infor: {}</b><br/>{}<br/>EW: {}<br/>NS: {}<br/>cog: {}<br/>spd: {}<br/>date: {}<br/>time: {}");
                '''.format(_item['lat'], _item['lon'], _item['mmsi'], _item['mmsi'], ship_name, _item['EW'], _item['NS'], _item['cog'], _item['spd'], _item['lon'], _item['date'], _item['time'])
    
    sc_scripts = _template.render(leafletjs=leafletjs, center_lt=center_lt, center_lg=center_lg, sc_js=sc_js)
    resp = make_response(render_template('test.html', back_url=url_for('seacomcam.ship2s'), caption='Seacom cloudCamera ' + str(o_current.ship_name), o_item=o_current, sc_scripts=sc_scripts))
    
    if member['is_anonymous']:
        expire_date = datetime.now()
        expire_date = expire_date + timedelta(days=90)
        resp.set_cookie(cookies_name, '{}_{}'.format(member['id'], member['token']), expires=expire_date)
    
    return resp


    # return render_template('test.html', back_url = url_for('seacomcam.ship2s'), caption = 'Seacom cloudCamera ' + str(o_current.ship_name), o_item= o_current ,sc_scripts=sc_scripts)


# @login_required
# test
@seacomcam_blueprint.route('/ship2s', methods=['GET', 'POST'])
def ship2s():
    member = check_token()
    print(member)
    if member['nothing'] is not None:
        return member['nothing']
    if member['username'] is None:
         headers = request.headers
         token = ''
         id = ''
         if 'token' in headers: token = str(headers['token'])
         if 'id' in headers: id = str(headers['id'])
         message = 'Don not have access right. Please contact your assistance{}. tokem {} id{}!'.format(request.get_json,token, id)
         return render_template('nothing.html', caption='Error', message = message)
    ships = member['member'].getShips(isId = True)
    print('ships list')
    # for ship in ships:
    #     print(ship.ship_name)
    from app.models import scShip
    class xEmpty(scShip):
        pass
    page = request.args.get('page', 1, type=int)
    per_page = app.config['ITEMS_PER_PAGE']
    # query = Notification.query.filter(Notification.id.in_(my_list)).all()
    o_items = xEmpty.query.filter(xEmpty.id.in_(ships)).order_by(xEmpty.id.asc()).paginate(page,per_page, False)
    total = o_items.total
    _template = Template(_map_str)
    leafletjs = url_for('static', filename='leaflet/leaflet.js')
    center_lt = 16.7806659
    center_lg = 108.9448516
    sc_js = ''

    ############ fetch SOS information #############
    sos_info = {}
    for ship in o_items.items:
        sos = scSOS.query.filter_by(sc_ship_id = ship.id, enable = True).first()
        if sos:
            sos_info[ship.id] = sos
    for item in o_items.items:
        LastInfor = item.getLastInfor()
    if 'items' in LastInfor and len(LastInfor['items']) > 0:
        for _item in LastInfor['items']:
            ship_name = _item['company'] + ':' + item.ship_name + '/' + str(_item['mmsi'])
            if _item['type'] == 'gnss':
                center_lt = _item['lat']
                center_lg = _item['lon']
                sc_js += '''
                    var lt = String({});
                    var lg = String({});
                    var vessel_{}_{} = L.marker([parseFloat(lt), parseFloat(lg)]).addTo(map).bindPopup("<b>Infor: {}</b><br/>{}<br/>EW: {}<br/>NS: {}<br/>cog: {}<br/>spd: {}<br/>date: {}<br/>time: {}");
                '''.format(_item['lat'], _item['lon'], _item['mmsi'], _item['mmsi'], ship_name, _item['EW'], _item['NS'], _item['cog'], _item['spd'], _item['lon'], _item['date'], _item['time'])
                pass
            if item.id in sos_info:
                sos = sos_info[item.id]
                sc_js += '''
                    var sos_marker = L.marker([parseFloat({}), parseFloat({})]).addTo(map).bindPopup("<b>SOS Alert</b><br/>Longitude: {}<br/>Latitude: {}<br/>Activation Date: {}");
                    sos_marker.on('mouseover', function (e) {
                        var popup = e.target.getPopup();
                        popup.setContent("<b>SOS Alert</b><br/>Longitude: {}<br/>Latitude: {}<br/>Activation Date: {}<br/>Data: {}");
                        popup.update();
                    });
                '''.format(sos.longitude, sos.latitude, sos.longitude, sos.latitude, sos.activation_date, sos.longitude, sos.latitude, sos.activation_date, sos.data)
    sc_scripts = _template.render(leafletjs=leafletjs, center_lt=center_lt, center_lg=center_lg, sc_js=sc_js)
    pagination = Pagination(page=page, per_page=per_page, total=total, css_framework='bootstrap4')
    resp = make_response(render_template('tests.html', o_items=o_items.items, caption = 'Seacom cloudCameras List', pagination=pagination, edit_url = 'seacomcam.ship2s', sc_scripts=sc_scripts, sos_info=sos_info))
    if member['is_anonymous']:
        expire_date = datetime.now() 
        expire_date = expire_date + timedelta(days=90)
        resp.set_cookie(cookies_name, '{}_{}'.format(member['id'], member['token']))
    return resp
    
    # for item in o_items.items:
    #     LastInfor = item.getLastInfor()
    #     if 'items' in LastInfor and len(LastInfor['items'])>0:
    #         for _item in LastInfor['items']:
    #             ship_name = _item['company']+':'+item.ship_name+'/'+str(_item['mmsi'])
    #             if _item['type'] == 'gnss':
                    
    #                 center_lt = _item['lat']
    #                 center_lg = _item['lon']
    #                 sc_js += '''
    #                     var lt = String({});
    #                     var lg = String({});
    #                     var vessel_{}_{} = L.marker([parseFloat(lt), parseFloat(lg)]).addTo(map).bindPopup("<b>Infor: {}</b><br/>{}<br/>EW: {}<br/>NS: {}<br/>cog: {}<br/>spd: {}<br/>date: {}<br/>time: {}");
    #                 '''.format(_item['lat'], _item['lon'], _item['mmsi'],_item['mmsi'],ship_name, _item['EW'],_item['NS'], _item['cog'], _item['spd'], _item['lon'], _item['date'], _item['time'])
    #                 pass
    # sc_scripts = _template.render(leafletjs = leafletjs, center_lt = center_lt, center_lg=center_lg, sc_js= sc_js)
    # pagination = Pagination(page=page, per_page=per_page, total=total, css_framework='bootstrap4')
    # resp = make_response(render_template('tests.html', o_items = o_items.items, caption = 'Seacom cloudCameras List', pagination = pagination, edit_url = 'seacomcam.ship2s',sc_scripts=sc_scripts))
    # if member['is_anonymous']:
    #     expire_date = datetime.now()
    #     # expire_date = expire_date + timedelta(days=90)
    #     resp.set_cookie(cookies_name, '{}_{}'.format(member['id'],member['token']))
    # return resp 

@seacomcam_blueprint.route('/ships', methods=['GET', 'POST'])
def ships():
    member = check_token()
    print(member)
    if member['nothing'] is not None:
        return member['nothing']
    if member['username'] is None:
         headers = request.headers
         token = ''
         id = ''
         if 'token' in headers: token = str(headers['token'])
         if 'id' in headers: id = str(headers['id'])
         message = 'Don not have access right. Please contact your assistance{}. tokem {} id{}!'.format(request.get_json,token, id)
         return render_template('nothing.html', caption='Error', message = message)
    ships = member['member'].getShips(isId = True)
    print('ships list')
    # for ship in ships:
    #     print(ship.ship_name)
    from app.models import scShip
    class xEmpty(scShip):
        pass
    page = request.args.get('page', 1, type=int)
    per_page = app.config['ITEMS_PER_PAGE']
    # query = Notification.query.filter(Notification.id.in_(my_list)).all()
    o_items = xEmpty.query.filter(xEmpty.id.in_(ships)).order_by(xEmpty.id.asc()).paginate(page,per_page, False)
    total = o_items.total
    _template = Template(_map_str)
    leafletjs = url_for('static', filename='leaflet/leaflet.js')
    center_lt = 16.7806659
    center_lg = 108.9448516
    sc_js = ''
    
    for item in o_items.items:
        LastInfor = item.getLastInfor()
        if 'items' in LastInfor and len(LastInfor['items'])>0:
            for _item in LastInfor['items']:
                ship_name = _item['company']+':'+item.ship_name+'/'+str(_item['mmsi'])
                if _item['type'] == 'gnss':
                    
                    center_lt = _item['lat']
                    center_lg = _item['lon']
                    sc_js += '''
                        var lt = String({});
                        var lg = String({});
                        var vessel_{}_{} = L.marker([parseFloat(lt), parseFloat(lg)]).addTo(map).bindPopup("<b>Infor: {}</b><br/>{}<br/>EW: {}<br/>NS: {}<br/>cog: {}<br/>spd: {}<br/>date: {}<br/>time: {}");
                    '''.format(_item['lat'], _item['lon'], _item['mmsi'],_item['mmsi'],ship_name, _item['EW'],_item['NS'], _item['cog'], _item['spd'], _item['lon'], _item['date'], _item['time'])
                    pass
    sc_scripts = _template.render(leafletjs = leafletjs, center_lt = center_lt, center_lg=center_lg, sc_js= sc_js)
    pagination = Pagination(page=page, per_page=per_page, total=total, css_framework='bootstrap4')
    resp = make_response(render_template('cam_ships.html', o_items = o_items.items, caption = 'Seacom cloudCameras List', pagination = pagination, edit_url = 'seacomcam.ship',sc_scripts=sc_scripts))
    if member['is_anonymous']:
        expire_date = datetime.now()
        # expire_date = expire_date + timedelta(days=90)
        resp.set_cookie(cookies_name, '{}_{}'.format(member['id'],member['token']))
    return resp 
    # return render_template('cam_ships.html', o_items = o_items.items, caption = 'Seacom cloudCameras List', pagination = pagination, edit_url = 'seacomcam.ship',sc_scripts=sc_scripts)
# -------------------------------------------------------------------------------
# Journey for update and list one table
# -------------------------------------------------------------------------------
# @login_required
@seacomcam_blueprint.route('/journey/<int:id>', methods=['GET', 'POST'])
def journey(id):
    member = check_token()
    print(member)
    if member['nothing'] is not None:
        return member['nothing']
    if member['username'] is None:
         headers = request.headers
         token = ''
         id = ''
         if 'token' in headers: token = str(headers['token'])
         if 'id' in headers: id = str(headers['id'])
         message = 'Don not have access right. Please contact your assistance{}. tokem {} id{}!'.format(request.get_json,token, id)
         return render_template('nothing.html', caption='Error', message = message)
    from app.models import scJourney, scShip
    class xEmpty(scJourney):
        pass
    
    i_id = int(id)
    class EmptyForm(FlaskForm):
        journey_name = StringField('journey_name', validators=[Length(min=2, max=140)])
        start_date = DateField('start_date', format='%Y-%m-%d')
        end_date = DateField('end_date', format='%Y-%m-%d')
        enable = BooleanField('enable')
        sc_ship_id = SelectField('sc_ship_id', choices=[], coerce=int)
        if int(i_id) > 0:
            attachment = FileField('Attached file KML', validators=[
                FileAllowed(['kml'])
            ])
        submit = SubmitField('Submit')

    i_id = int(id)
    form = EmptyForm()
    scShips = scShip.query.all()
    form.sc_ship_id.choices = [(g.id, g.ship_name) for g in scShips]
    if int(i_id) == 0:
        return redirect(url_for('seacomcam.journeys'))
    if int(i_id) != 0:
        o_current = xEmpty.query.filter_by(id=id).first()
    return render_template('cam_journey.html', back_url = url_for('seacomcam.journeys'), caption = 'Seacom journey ' + str(id), o_current = o_current)

# @login_required
@seacomcam_blueprint.route('/journeys', methods=['GET', 'POST'])
def journeys():
    member = check_token()
    # print(member)
    if member['nothing'] is not None:
        return member['nothing']
    if member['username'] is None:
         headers = request.headers
         token = ''
         id = ''
         if 'token' in headers: token = str(headers['token'])
         if 'id' in headers: id = str(headers['id'])
         message = 'Don not have access right. Please contact your assistance{}. tokem {} id{}!'.format(request.get_json,token, id)
         return render_template('nothing.html', caption='Error', message = message)
    from app.models import scJourney, scShip
    class xEmpty(scJourney):
        pass
    from app.forms import EmptyForm
    page = request.args.get('page', 1, type=int)
    per_page = app.config['ITEMS_PER_PAGE']
    per_page = 40*160
    o_items = scShip.query.order_by(scShip.id.asc()).paginate(page,per_page, False)
    total = o_items.total
    pagination = Pagination(page=page, per_page=per_page, total=total, css_framework='bootstrap4')
    return render_template('cam_journeys.html', o_items = o_items.items, caption = 'List of Journeys', pagination = pagination, edit_url = 'seacomcam.journey')


def check_token():
    try:
        resp = {}
        resp['username'] = None
        resp['id'] = -1
        resp['member'] = None
        resp['token'] = ''
        resp['is_anonymous'] = True
        resp['set_cookie'] = False
        resp['nothing'] = None
        
        if not current_user.is_anonymous:
            resp['is_anonymous'] = False
            username = current_user.username
            member = scMember.query.filter_by(username=username).first()
            if member is None:
                return resp
            else:
                resp['username'] = member.username
                resp['id'] = member.id
                resp['member']  = member
                return resp
        # check post
        
        data = request.values
        msg = []
        if "id" in data and "token" in data:
            token = data['token']
            id = data['id']
            s = Serializer(app.config['SECRET_KEY'])
            data = s.loads(token.encode('utf-8'))
            if int(data.get('confirm')) != int(id):
                pass
            else:
                member = scMember.query.filter_by(id=int(id)).first()
                if member is None:
                    return resp
                s = Serializer(app.config['SECRET_KEY'])
                data = s.loads(token.encode('utf-8'))
                if int(data.get('confirm')) != int(id):
                    return resp
                else:
                    expiration = 60*60*24*7
                    s = Serializer(app.config['SECRET_KEY'], expiration)
                    token = s.dumps({'confirm': id}).decode('utf-8')
                    resp['username'] = member.username
                    resp['id'] = member.id
                    resp['member']  = member
                    resp['token'] = token
                    return resp
        headers = request.headers
        if 'Authorization' in headers or 'token' in headers:
            if "id" not in headers:
                return resp
            if 'Authorization' in headers:
                bearer = headers.get('Authorization')    # Bearer YourTokenHere
                token = bearer.split()[1]  # YourTokenHere
            else:
                token = headers.get('token')    # Bearer YourTokenHere
            id = headers['id']
            member = scMember.query.filter_by(id=int(id)).first()
            if member is None:
                return resp
            s = Serializer(app.config['SECRET_KEY'])
            data = s.loads(token.encode('utf-8'))
            if int(data.get('confirm')) != int(id):
                return resp
            else:
                expiration = 60*60*24*7
                s = Serializer(app.config['SECRET_KEY'], expiration)
                token = s.dumps({'confirm': int(id)}).decode('utf-8')
                resp['username'] = member.username
                resp['id'] = member.id
                resp['member']  = member
                resp['token'] = token
                return resp
        s_token = request.cookies.get(cookies_name)
        if s_token:
            pass
            id = s_token.split('_')[0]
            token = s_token[len(id)+1:]
            s = Serializer(app.config['SECRET_KEY'])
            data = s.loads(token.encode('utf-8'))
            if int(data.get('confirm')) != int(id):
                pass
            else:
                member = scMember.query.filter_by(id=int(id)).first()
                if member is None:
                    return resp
                s = Serializer(app.config['SECRET_KEY'])
                data = s.loads(token.encode('utf-8'))
                if int(data.get('confirm')) != int(id):
                    pass
                    # return resp
                else:
                    expiration = 60*60*24*7
                    s = Serializer(app.config['SECRET_KEY'], expiration)
                    token = s.dumps({'confirm': id}).decode('utf-8')
                    resp['username'] = member.username
                    resp['id'] = member.id
                    resp['member']  = member
                    resp['set_cookie'] = True
                    resp['token'] = token
                    return resp
        return resp
    except Exception as e:
        t_msg = str(e)
        message = 'Error occured. Please contact your assistance. request: {}, Error {}!'.format(request.get_json, t_msg)
        nothing = make_response(render_template('nothing.html', caption='Error', message = message))
        nothing.set_cookie(cookies_name, '', expires=0)
        # nothing.delete_cookie(cookies_name)
        resp['nothing'] =  nothing
        return resp