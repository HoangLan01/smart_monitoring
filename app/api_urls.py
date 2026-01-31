from flask import Blueprint, render_template, flash, redirect, url_for, request, send_file, send_from_directory, session, Response
from flask_login import current_user, login_user
from flask_login import login_required
import os
from pathlib import Path
from app import app, db
from auth.models import User

root_save_path = ''
try:
    root_save_path = os.path.abspath(os.path.dirname(__file__))
    root_save_path = Path(root_save_path).parent
except:
    root_save_path = os.getcwd()

from flask import jsonify

ALLOWED_EXTENSIONS = ['txt', 'pdf', 'png', 'jpg', 'jpeg', 'gif']
def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def action(path, username, lat, lon, cmd=None):
    u = User.query.filter_by(username=username).first()
    username = username
    result = False
    error_code = 0
    description = ''
    image = ''
    error_code = 5
    description = 'username is not exist'
    return {
        'username': username,
        'result': result,
        'error_code': error_code,
        'description': description,
        'image': image
    }

def password_check(password):
    import re
    """
    Verify the strength of 'password'
    Returns a dict indicating the wrong criteria
    A password is considered strong if:
        8 characters length or more
        1 digit or more
        1 symbol or more
        1 uppercase letter or more
        1 lowercase letter or more
    """

    # calculating the length
    length_error = len(password) < 8

    # searching for digits
    digit_error = re.search(r"\d", password) is None

    # searching for uppercase
    uppercase_error = re.search(r"[A-Z]", password) is None

    # searching for lowercase
    lowercase_error = re.search(r"[a-z]", password) is None

    # searching for symbols
    symbol_error = re.search(r"[ !#$%&'()*+,-./[\\\]^_`{|}~"+r'"]', password) is None

    # overall result
    password_ok = not ( length_error or digit_error or uppercase_error or lowercase_error or symbol_error )

    return {
        'password_ok' : password_ok,
        'length_error' : length_error,
        'digit_error' : digit_error,
        'uppercase_error' : uppercase_error,
        'lowercase_error' : lowercase_error,
        'symbol_error' : symbol_error,
    }

api_blueprint = Blueprint('api', __name__,)

@api_blueprint.route('/')
def index():
    resp = {
        'resp': True
    }
    return jsonify(resp)

@api_blueprint.route('/status', methods=['GET', 'POST'])
def status():
    import time
    # time.sleep(10)
    return jsonify({"status": "ok"})

# API for mobile application
from app import csrf

@csrf.exempt
@api_blueprint.route('/faceid', methods=['GET', 'POST'])
def faceid():
    if request.method == 'POST':
        # check if the post request has the file part
        lat = 0
        lon = 0
        cmd = "PING"
        if "latitude" in request.values:
            lat = request.values["latitude"]
        if "longitude" in request.values:
            lon = request.values["longitude"]
        if "cmd" in request.values:
            cmd = request.values["cmd"]
        print(request.values)
        if 'file' not in request.files:
            flash('No file part')
            return redirect(request.url)
        file = request.files['file']
        # if user does not select file, browser also
        # submit an empty part without filename
        if file.filename == '':
            flash('No selected file')
            return redirect(request.url)
        # from app.commons import allowed_file
        from werkzeug.utils import secure_filename
        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            from PIL import Image, ExifTags

            try:
                image=Image.open(filepath)

                for orientation in ExifTags.TAGS.keys():
                    if ExifTags.TAGS[orientation]=='Orientation':
                        break
                
                exif = image._getexif()
                if exif is not None:
                    if exif[orientation] == 3:
                        image=image.rotate(180, expand=True)
                    elif exif[orientation] == 6:
                        image=image.rotate(270, expand=True)
                    elif exif[orientation] == 8:
                        image=image.rotate(90, expand=True)

                    image.save(filepath)
                    image.close()
            except (AttributeError, KeyError, IndexError):
                pass
            return jsonify(action(os.path.join(app.config['UPLOAD_FOLDER'], filename), request.form['username'], lat, lon, cmd))
            return redirect(url_for('uploaded_file',
                                    filename=filename))
    return '''
    <!doctype html>
    <title>Upload new File</title>
    <h1>Upload new File</h1>
    <form method=post enctype=multipart/form-data>
        <input type="text" name="username" value="seacom">
        <input type="text" name="longitude" value="12.12">
        <input type="text" name="latitude" value="12.12">
        <input type=file name=file>
        <input type=submit value=Upload>
    </form>
    '''
# @csrf.exempt
# @api_blueprint.route('/login', methods=['GET', 'POST'])
# def login_mobile():
#     if request.method == 'POST':        
#         if "username" not in request.values or "password" not in request.values:
#             return jsonify({"success": False, "error_code": 1, "description": "wrong method"})
#         user = User.query.filter_by(username=request.values["username"]).first()
#         if user is None or not user.check_password(request.values["password"]):
#             return jsonify({"success": False, "error_code": 2, "description": "username or password is incorrect"})
#         return jsonify({"success": True})

# Add for mobile login

from app.forms import EmptyForm1, EmptyForm

@login_required
@api_blueprint.route('/empty', methods=['GET', 'POST'])
def empty():
    return render_template('empty.html', form=EmptyForm())


@login_required
@api_blueprint.route('/empty1', methods=['GET', 'POST'])
def empty1():
    return render_template('empty.html', form=EmptyForm1())

@api_blueprint.route('/mobile/login', methods=['GET', 'POST'], strict_slashes=False)
def mobile_login():
    data = request.values
    if "username" not in data or "password" not in data:
        return jsonify({"success": False, "error_code": 1, "description": "wrong method"})
    user = User.query.filter_by(username=data["username"]).first()
    if user is None or not user.check_password(data["password"]):
        return jsonify({"success": False, "error_code": 2, "description": "username or password is incorrect"})
    return jsonify({"success": True})

@api_blueprint.route('/mobile/logon', methods=['GET', 'POST'], strict_slashes=False)
def mobile_logon():
    data = request.values
    if "username" not in data or "password" not in data:
        print('1')
        return redirect(url_for('login'))
        return jsonify({"success": False, "error_code": 1, "description": "wrong method"})
    user = User.query.filter_by(username=data["username"]).first()
    if user is None or not user.check_password(data["password"]):
        print('2')
        return redirect(url_for('login'))
        return jsonify({"success": False, "error_code": 2, "description": "username or password is incorrect"})
    print('success')

    login_user(user)
    return redirect(url_for('dashboard'))
    return jsonify({"success": True})

# api for scMember

from app.models import scMember
from itsdangerous import TimedJSONWebSignatureSerializer as Serializer

@csrf.exempt
@api_blueprint.route('/login', methods=['GET','POST'])
def api_login():
    data = request.values
    if "username" not in data or "password" not in data:
        msg = {"status" : { "type" : "failure" ,   "message" : "Missing Data"}}
        return jsonify(msg)
    username = request.form.get('username')
    password = request.form.get('password')
    if not username:
        username = request.values["username"]
    if not password:
        password = request.values["password"]
    # print (password)


    msg = ""
    if not username or not password : 
        msg = {"status" : { "type" : "failure" ,   "message" : "Missing Data"}}
        return jsonify(msg)
    
    member = scMember.query.filter_by(username=username).first()
    # print(member.username)
    if member is None or not member.check_password(password) :
        msg = {"status" : { "type" : "failure" ,   "message" : "Username or password incorrect"}}
    else:
        expiration = 60*60*24*7
        # expiration = 60
        s = Serializer(app.config['SECRET_KEY'], expiration)
        token = s.dumps({'confirm': int(member.id)}).decode('utf-8')
        msg = {"status" : { "type" : "success" ,
                             "message" : "You logged in"} , 
               "data" : {"user" : member.getJsonData() },
               "token" : token
        }

    return jsonify(msg)

@csrf.exempt
@api_blueprint.route('/token', methods=['GET','POST'])
def api_token():
    data = request.values
    msg = []
    if "id" not in data or "token" not in data:
        msg = []
        return jsonify(msg)
    try:
        token = data['token']
        id = data['id']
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
    msg = [{}]
    return jsonify(msg)
    
@csrf.exempt
@api_blueprint.route('/register', methods=['POST'])
def api_register():
    username = request.form.get('username')
    fullname = request.form.get('fullname')
    password = request.form.get('password')
    email = request.form.get('email')
    if not username:
        username = request.values["username"]
    if not password:
        password = request.values["password"]
    if not fullname:
        fullname = request.values["fullname"]
    if not email:
        email = request.values["email"]
    print(username)
    message = "username: {}, fullname: {}, email: {}, password length {}".format(username,fullname, email, len(password) )
    msg = {"status" : { "type" : "failure" ,   "message" : "Do not know. Your register information: "+message}}
    if not username or not password or not email or not fullname :
        message = "username: {}, fullname: {}, email: {}, password length {}".format(username,fullname, email, len(password) )
        msg = {"status" : { "type" : "failure" ,   "message" : "missing data. "+message}}
        return jsonify(msg)
    
    if scMember.query.filter_by(username=username).count() == 1 : 
        msg = {"status" : { "type" : "failure" ,   "message" : "username already taken"}}
        return jsonify(msg)
    
    if scMember.query.filter_by(email=email).count() == 1 : 
        msg = {"status" : { "type" : "failure" ,   "message" : "email already taken"}}
        return jsonify(msg)
    try:
        u = scMember()
        u.username = username 
        u.fullname = fullname
        u.email = email 
        u.set_password(password) 

        db.session.add(u)
        db.session.commit() 
    except:
        message = "username: {}, fullname: {}, email: {}, password length {}".format(username,fullname, email, len(password) )
        msg = {"status" : { "type" : "failure" ,   "message" : "Can not insert to database. Your register information: "+message}}
        return jsonify(msg)

    msg = {"status" : { "type" : "success" ,   "message" : "You have registered"}}
    return jsonify(msg)

@csrf.exempt
@api_blueprint.route('/changepassword', methods=['GET','POST'],strict_slashes=False)
def changepassword():
    data = request.values
    msg = []
    print('member.journey_monitor 0')
    if "id" not in data or "token" not in data:
        msg = []
        pass
        return jsonify(msg)
    id = data['id']
    token = data['token']
    if not check_token(id, token):
        pass
        return jsonify(msg)
    
    password = request.form.get('password')
    repeat_password = request.form.get('repeat_password')
    
    if not password:
        password = request.values["password"]
    if not repeat_password:
        repeat_password = request.values["repeat_password"]
    if not password or not repeat_password:
        msg = {"status" : { "type" : "failure" ,   "message" : "missing data."}}
        return jsonify(msg)
    if password!=repeat_password:
        msg = {"status" : { "type" : "failure" ,   "message" : "password != repeat_password."}}
        return jsonify(msg)
    if len(password) < 8:
        msg = {"status" : { "type" : "failure" ,   "message" : "length of password is shorter than 8"}}
        return jsonify(msg)
    
    if scMember.query.filter_by(id=int(id)).count() != 1 : 
        msg = {"status" : { "type" : "failure" ,   "message" : "username do not exists"}}
        return jsonify(msg)
    
    
    
    try:
        member = scMember.query.filter_by(id=int(id)).first()
        member.set_password(password) 
        db.session.commit() 
    except:
        msg = {"status" : { "type" : "failure" ,   "message" : "Can not change password"}}
        return jsonify(msg)

    msg = {"status" : { "type" : "success" ,   "message" : "You have changed your password"}}
    return jsonify(msg)

def check_token(id, token):
    try:
        s = Serializer(app.config['SECRET_KEY'])
        data = s.loads(token.encode('utf-8'))
        if int(data.get('confirm')) != int(id):
            return False
        else:
            return True
    except:
        return False
    return True

@csrf.exempt
@api_blueprint.route('/journeys', methods=['GET','POST'],strict_slashes=False)
def journeys():
    data = request.values
    msg = []
    print('member.journey_monitor 0')
    if "id" not in data or "token" not in data:
        msg = []
        pass
        return jsonify(msg)
    id = data['id']
    token = data['token']
    if not check_token(id, token):
        pass
        return jsonify(msg)
    journeys = []
    _list = []
    print('member.journey_monitor 1')
    from app.models import scMember
    member = scMember.query.filter_by(id=id).first()
    for item_captain in member.sc_captains:
        for item_ship in item_captain.sc_ships:
            for item_journey in item_ship.sc_journeys:
                params = {}
                params['id'] = item_journey.id
                params['journey_name'] = item_journey.journey_name
                params['ship_name'] = item_ship.ship_name
                params['start_date'] = item_journey.start_date
                params['enable'] = item_journey.enable
                journeys.append(params)
                _list.append(item_journey.id)
                pass
            pass
    print('member.journey_monitor 2')
    for item_shipowner in member.sc_shipowners:
        for item_ship in item_shipowner.sc_ships:
            for item_journey in item_ship.sc_journeys:
                params = {}
                params['id'] = item_journey.id
                params['journey_name'] = item_journey.journey_name
                params['ship_name'] = item_ship.ship_name
                params['start_date'] = item_journey.start_date
                params['enable'] = item_journey.enable
                journeys.append(params)
                _list.append(item_journey.id)
                pass
            pass

            pass
    # sc_shipowners
    # sc_contacts
    for item_contact in member.sc_contacts:
        if item_contact.sc_contract:
            for item_ship in item_contact.sc_contract.sc_shipowner.sc_ships:
                for item_journey in item_ship.sc_journeys:
                    params = {}
                    params['id'] = item_journey.id
                    params['journey_name'] = item_journey.journey_name
                    params['ship_name'] = item_ship.ship_name
                    params['start_date'] = item_journey.start_date
                    params['enable'] = item_journey.enable
                    journeys.append(params)
                    _list.append(item_journey.id)
                    pass
                pass
        if item_contact.sc_ship:
            item_ship = item_contact.sc_ship
            for item_journey in item_ship.sc_journeys:
                params = {}
                params['id'] = item_journey.id
                params['journey_name'] = item_journey.journey_name
                params['ship_name'] = item_ship.ship_name
                params['start_date'] = item_journey.start_date
                params['enable'] = item_journey.enable
                journeys.append(params)
                _list.append(item_journey.id)
    print('member.journey_monitor 3')
    if member.journey_monitor:
        print('member.journey_monitor 4')
        from app.models import scJourney
        _journeys = scJourney.query.order_by(scJourney.id.desc()).limit(20)
        for item_journey in _journeys:
            if item_journey.id not in _list:
                item_ship = item_journey.sc_ship
                params = {}
                params['id'] = item_journey.id
                params['journey_name'] = item_journey.journey_name
                params['ship_name'] = item_ship.ship_name
                params['start_date'] = item_journey.start_date
                params['enable'] = item_journey.enable
                journeys.append(params)
                _list.append(item_journey.id)

        pass


    msg = {"status" : { "type" : "failure" ,   "message" : "Missing Data"}}
    return jsonify(journeys)

@csrf.exempt
@api_blueprint.route('/ships', methods=['GET','POST'],strict_slashes=False)
def ships():
    db.session.close()
    data = request.values
    msg = []
    if "id" not in data or "token" not in data:
        msg = []
        pass
        return jsonify(msg)
    id = data['id']
    token = data['token']
    if not check_token(id, token):
        pass
        return jsonify(msg)
    ships = []
    ids = []
    from app.models import scShip, scMember
    sc_member = scMember.query.filter_by(id=int(id)).first()
    if sc_member:
        for sc_captain in sc_member.sc_captains:
            for item in sc_captain.sc_ships:
                if item.id not in ids:
                    ids.append(item.id)
                    params = {}
                    params['id'] = item.id
                    params['ship_name'] = item.ship_name
                    params['captain'] = item.sc_captain.full_name
                    params['shipowner'] = item.sc_shipowner.full_name
                    isSOS = False
                    for sos in item.sc_soss:
                        if sos.enable:
                            isSOS = True
                    params['sos'] = 'ON' if isSOS else 'OFF'
                    isJourney = False
                    for journey in item.sc_journeys:
                        if journey.enable:
                            isJourney = True
                    params['journey'] = 'ON' if isJourney else 'OFF'
                    
                    ships.append(params)
                    # ships.append(item)
        # sc_member.sc_captains.sc_ships
        for sc_shipowner in sc_member.sc_shipowners:
            for item in sc_shipowner.sc_ships:
                if item.id not in ids:
                    ids.append(item.id)
                    params = {}
                    params['id'] = item.id
                    params['ship_name'] = item.ship_name
                    params['captain'] = item.sc_captain.full_name
                    params['shipowner'] = item.sc_shipowner.full_name
                    isSOS = False
                    for sos in item.sc_soss:
                        if sos.enable:
                            isSOS = True
                    params['sos'] = 'ON' if isSOS else 'OFF'
                    isJourney = False
                    for journey in item.sc_journeys:
                        if journey.enable:
                            isJourney = True
                    params['journey'] = 'ON' if isJourney else 'OFF'
                    ships.append(params)

        # sc_member.sc_shipowners.sc_ships
        for sc_contact in sc_member.sc_contacts:
            if sc_contact.sc_ship:
                item = sc_contact.sc_ship
                if item.id not in ids:
                    ids.append(item.id)
                    params = {}
                    params['id'] = item.id
                    params['ship_name'] = item.ship_name
                    params['captain'] = item.sc_captain.full_name
                    params['shipowner'] = item.sc_shipowner.full_name
                    isSOS = False
                    for sos in item.sc_soss:
                        if sos.enable:
                            isSOS = True
                    params['sos'] = 'ON' if isSOS else 'OFF'
                    isJourney = False
                    for journey in item.sc_journeys:
                        if journey.enable:
                            isJourney = True
                    params['journey'] = 'ON' if isJourney else 'OFF'
                    ships.append(params)

        # sc_member.sc_contacts.sc_ship

        pass
    if sc_member.ship_monitor:
        _ships = scShip.query.all()
        for item_ship in _ships:
            if item_ship.id not in ids:
                params = {}
                params['id'] = item_ship.id
                params['ship_name'] = item_ship.ship_name
                params['captain'] = item_ship.sc_captain.full_name
                params['shipowner'] = item_ship.sc_shipowner.full_name
                isSOS = False
                for sos in item_ship.sc_soss:
                    if sos.enable:
                        isSOS = True
                params['sos'] = 'ON' if isSOS else 'OFF'
                isJourney = False
                for journey in item_ship.sc_journeys:
                    if journey.enable:
                        isJourney = True
                params['journey'] = 'ON' if isJourney else 'OFF'

                ships.append(params)
                ids.append(item_ship.id)

        pass
    
    db.session.close()

    return jsonify(ships)


@csrf.exempt
@api_blueprint.route('/upload/photo', methods=['GET','POST'],strict_slashes=False)
def upload_photo():
    msg = []
    data = request.values
    if "id" not in data or "token" not in data:
        msg = []
        pass
        return jsonify(msg)
    id = data['id']
    token = data['token']
    print('1')
    if not check_token(id, token):
        pass
        return jsonify(msg)
    for key, value in data.items():
        print(key)
    print('2')
    if "journey_id" not in data:
        print('2. no journey_id')
        return jsonify(msg)
    print('3')

    msg = {}
    msg = {"status" : { "type" : "success" ,   "message" : "Your file uploaded"}}
    try:
        import base64
        from io import BytesIO
        from werkzeug.datastructures import FileStorage
        image = BytesIO(base64.b64decode(data['image']))
        file = FileStorage(stream = image)
        print('4')
    except Exception as e:
        t_msg = str(e)
        print(t_msg)
        msg = {"status" : { "type" : "failure" ,   "message" : "incorrect b64decode"}}
        print('5')
        return jsonify(msg)


    from app.models import scPhoto, scMember, scJourney, scPoint

    _point_id = 0

    try:
        _point = scPoint()
        _point.longitude = float(data['longitude'])
        _point.latitude = float(data['latitude'])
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
        _point.sc_journey_id = int(data['journey_id'])
        db.session.add(_point)
        db.session.commit()
        _point_id = _point.id
        print('6')

    except Exception as e:
        t_msg = str(e)
        print(t_msg)
        print('7')
        db.session.rollback()
        msg = []
        pass
        return jsonify(msg)
    try:
        from libs.cloudCameras import oEventID
        from libs.functions import name_to_unique
        from libs.cloudCameras.mgFiles import mgFileSave
        filename = 'no name.png'
        if 'name' in request.values:
            filename = request.values['name']
        external_id = oEventID()
        temp_filename, temp_file_extension = os.path.splitext(filename)
        filename = name_to_unique(temp_filename)+'.png'
        file.filename = filename
        mgFileSave(id=external_id, file=file)

        item = scPhoto()
        item.caption = 'Upload from app by Member ID '+data['id']
        item.sc_journey_id = int(data['journey_id'])
        item.sc_member_id = int(data['id'])
        item.external_id = external_id
        if _point_id>0:
            item.sc_point_id = _point_id
        db.session.add(item)
        db.session.commit()
        print('8 fileID {}'.format(external_id))
    except Exception as e:
        t_msg = str(e)
        print(t_msg)
        db.session.rollback()
        msg = []
        pass
        print('9')
        return jsonify(msg)
        pass

    # class xEmpty(scPhoto):
    #     pass
    print('10')
    msg = {}
    msg = {"status" : { "type" : "success" ,   "message" : "Your file uploaded"}}
    return jsonify(msg)
    


@csrf.exempt
@api_blueprint.route('/points', methods=['GET','POST'],strict_slashes=False)
def points():
    data = request.values
    msg = []
    print('0')
    if "id" not in data or "token" not in data:
        msg = []
        pass
        return jsonify(msg)
    id = data['id']
    token = data['token']
    print('1')
    if not check_token(id, token):
        pass
        return jsonify(msg)
    print('2')
    if "journey_id" not in data:
        return jsonify(msg)
    print('3')
    from app.models import scJourney
    _points = []
    items = scJourney.query.filter_by(id = int(data['journey_id'])).all()
    if len(items) ==0:
        return jsonify(msg)
    # .first().sc_points
    # items
    for item in items[0].sc_points:
        params = {}
        params['id'] = item.id
        params['journey_id'] = int(data['journey_id'])
        params['longitude'] = str(item.longitude)
        params['latitude'] = str(item.latitude)
        _points.append(params)
    print('4')
    return jsonify(_points)

@csrf.exempt
@api_blueprint.route('/telephones', methods=['GET','POST'],strict_slashes=False)
def telephones():
    data = request.values
    msg = []
    if "id" not in data or "token" not in data:
        print('No ID and or Token')
        msg = []
        pass
        return jsonify(msg)
    id = data['id']
    token = data['token']
    if not check_token(id, token):
        print('Wrong Token or TimeOUT')
        pass
        return jsonify(msg)
    
    sc_member = scMember.query.filter_by(id=int(id)).first()
    if sc_member:
        sc_telephones = sc_member.getTelephones()
        for item in sc_telephones:
            params = {}
            params['id'] = item.id
            params['telephone_number'] = item.telephone_number
            msg.append(params)

    return jsonify(msg)



@csrf.exempt
@api_blueprint.route('/cdrs', methods=['GET','POST'],strict_slashes=False)
def cdrs():
    data = request.values
    msg = []
    if "id" not in data or "token" not in data:
        msg = []
        pass
        return jsonify(msg)
    id = data['id']
    token = data['token']
    if not check_token(id, token):
        pass
        return jsonify(msg)
    if "telephone_id" not in data:
        msg = []
        pass
        return jsonify(msg)
    # telephone_number = data['telephone_number']
    telephone_id = data['telephone_id']
    from app.models import scEmpty, scTelephone, scCdr
    telItem = scTelephone.query.filter_by(id=int(telephone_id)).first()
    if not telItem:
        return jsonify(msg)

    items = scCdr.query.filter_by(acc_number=telItem.telephone_number).order_by(scCdr.id.asc())

    # <td>{{o_item.id}}</td>
#                 <td>{{o_item.acc_number}}</td>
#                 <td>{{o_item.call_start}}
#                 <td>{{o_item.call_end}}
#                 <td>{{o_item.duration}}
#                 <td>{{o_item.dest_name}}
#                 <td>{{o_item.dest_number}}
#                 <td>{{o_item.charge_account}}
    for item in items:
        params = {}
        params['id'] = item.id
        params['acc_number'] = item.acc_number
        params['call_start'] = item.call_start
        params['duration'] = item.duration
        params['dest_number'] = item.dest_number
        msg.append(params)

    return jsonify(msg)

@csrf.exempt
@api_blueprint.route('/soscount', methods=['GET','POST'])
def api_soscount():
    # data = request.values
    # if "id" not in data or "token" not in data:
    #     msg = {"count" : 0}
    #     return jsonify(msg)
    # id = data['id']
    # token = data['token']
    # if not check_token(id, token):
    #     msg = {"count" : 0}
    #     return jsonify(msg)
    from app.models import scSOS
    soscount = scSOS.query.filter_by(enable=True).count()
    msg = {"count" : soscount}
    return jsonify(msg)

@csrf.exempt
@api_blueprint.route('/sos', methods=['GET','POST'])
def api_sos():
    data = request.values
    if "id" not in data or "token" not in data:
        msg = {"status" : { "type" : "failure" ,   "message" : "Missing Data"}}
        return jsonify(msg)
    id = data['id']
    token = data['token']
    if not check_token(id, token):
        msg = {"status" : { "type" : "failure" ,   "message" : "Missing Data"}}
        return jsonify(msg)
    caption = request.form.get('caption')
    if not caption:
        caption = request.values["caption"]
    ship_id = request.form.get('ship_id')
    if not ship_id:
        ship_id = request.values["ship_id"]
    msg = ""
    if not caption or not ship_id: 
        msg = {"status" : { "type" : "failure" ,   "message" : "Missing Data"}}
        return jsonify(msg)
    from app.models import scSOS
    xSOS = scSOS()
    xSOS.caption = caption
    xSOS.sc_ship_id = int(ship_id)
    xSOS.sc_member_id = int(id)
    xSOS.enable = True
    try:
        db.session.add(xSOS)
        db.session.commit()
        xSOS.UpdateNotify()
        msg = {"status" : { "type" : "success" ,
                             "message" : "You logged in"} 
        }
        return jsonify(msg)
    except:
        db.session.rollback()
        msg = {"status" : { "type" : "failure" ,   "message" : "Error"}}
        return jsonify(msg)

@csrf.exempt
@api_blueprint.route('/sos_onoff', methods=['GET','POST'])
def sosonoff():
    data = request.values
    print(data)
    if "id" not in data or "token" not in data:
        msg = {"status" : { "type" : "failure" ,   "message" : "Missing Data"}}
        return jsonify(msg)
    id = data['id']
    token = data['token']
    if not check_token(id, token):
        msg = {"status" : { "type" : "failure" ,   "message" : "Missing Data"}}
        return jsonify(msg)
    caption = 'SOS ON_OFF'
    ship_id = request.form.get('ship_id')
    if not ship_id:
        ship_id = request.values["ship_id"]
    msg = ""
    if not caption or not ship_id: 
        msg = {"status" : { "type" : "failure" ,   "message" : "Missing Data"}}
        return jsonify(msg)
    from app.models import scSOS, scShip, scPoint
    
    isON = False
    if data['sos'] =='ON':
        isON = True
    else:
        isON = False
    ship = scShip.query.filter_by(id = int(ship_id)).first()
    isSOS = False
    for sos in ship.sc_soss:
        if sos.enable:
            isSOS = True
    if ship:
        caption = ship.ship_name + ' SOS ON_OFF'

    if isON and not isSOS:
        _point_id = 0
        try:
            _point = scPoint()
            _point.longitude = float(data['longitude'])
            _point.latitude = float(data['latitude'])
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
            # _point.sc = int(data['journey_id'])
            db.session.add(_point)
            db.session.commit()
            
            _point_id = _point.id

        except:
            db.session.rollback()
        xSOS = scSOS()
        xSOS.caption = caption
        xSOS.sc_ship_id = int(ship_id)
        xSOS.sc_member_id = int(id)
        if _point_id> 0:
            xSOS.sc_point_id = _point_id
        xSOS.enable = True
        try:
            db.session.add(xSOS)
            db.session.commit()
            xSOS.UpdateNotify()
            db.session.close()
            msg = {"status" : { "type" : "success" ,
                                "message" : "You logged in"} 
            }
            return jsonify(msg)
        except:
            db.session.rollback()
            msg = {"status" : { "type" : "failure" ,   "message" : "Error"}}

            return jsonify(msg)
        finally:
            db.session.close()
            msg = {"status" : { "type" : "success" ,
                                "message" : "You logged in"} 
            }
            return jsonify(msg)
    if not isON and isSOS:
        pass
        from sqlalchemy import or_, and_
        # items = db.session.query(scSOS).filter(and_(scSOS.sc_ship_id == int(ship_id), scSOS.enable==True)).all()
        items = db.session.query(scSOS).filter(and_(scSOS.sc_ship_id == int(ship_id), scSOS.enable==True)).limit(100).all()
        for item in items:
            item.enable = False
            try:
                db.session.commit()
                item.UpdateNotify()
            except:
                db.session.rollback()
        msg = {"status" : { "type" : "success" ,   "message" : "success"}}
        print('sos: 0')
        db.session.close()
        return jsonify(msg)
        



        sc_ship = scShip.query.filter_by(id=int(ship_id)).first()
        # sc_soss = scSOS.query.filter_by(sc_ship_id=int(ship_id)).all()
        for item in sc_ship.sc_soss:
            print('sos: 1')
            if item.enable:
                print('sos: 2')
                item.enable = False
                try:
                    db.session.commit()

                    msg = {"status" : { "type" : "success" ,
                                "message" : "You logged in"} 
                        }
                    print('sos: 3')
                    # return jsonify(msg)
                except:
                    db.session.rollback()
                    print('sos: 4')
                    msg = {"status" : { "type" : "failure" ,   "message" : "Error"}}
                    # return jsonify(msg)
                finally:
                    pass
                    # db.session.close()
        db.session.close()
        msg = {"status" : { "type" : "success" ,   "message" : "success"}}
        print('sos: 5')
        return jsonify(msg)
    msg = {"status" : { "type" : "success" ,   "message" : "success"}}
    print('sos: 6')
    return jsonify(msg)

@csrf.exempt
@api_blueprint.route('/journey_onoff', methods=['GET','POST'])
def journey_onoff():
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
    data = request.values
    print(data)
    if "id" not in data or "token" not in data:
        msg = {"status" : { "type" : "failure" ,   "message" : "Missing Data"}}
        return jsonify(msg)
    id = data['id']
    token = data['token']
    if not check_token(id, token):
        msg = {"status" : { "type" : "failure" ,   "message" : "Missing Data"}}
        return jsonify(msg)
    caption = 'Journey'
    ship_id = request.form.get('ship_id')
    if not ship_id:
        ship_id = request.values["ship_id"]
    msg = ""
    if not caption or not ship_id: 
        msg = {"status" : { "type" : "failure" ,   "message" : "Missing Data"}}
        return jsonify(msg)
    from app.models import scJourney, scShip, scPoint
    
    isON = False
    if data['journey'] =='ON':
        isON = True
    else:
        isON = False
    ship = scShip.query.filter_by(id = int(ship_id)).first()
    if ship:
        caption = ship.ship_name + ' ' + yyyymmdd
    if isON:
        xJourney = scJourney()
        xJourney.journey_name = caption
        xJourney.enable = True
        xJourney.sc_ship_id = int(ship_id)
        if ship.sc_captain:
            xJourney.sc_captain_id = ship.sc_captain.id
        if ship.sc_boxs.count()>0:
            xJourney.sc_box_id = ship.sc_boxs.first().id
        
        xJourney.start_date = datetime.utcnow()
        xJourney.end_date = datetime.utcnow()
        try:
            db.session.add(xJourney)
            db.session.commit()
            msg = {"status" : { "type" : "success" ,
                                "message" : "You logged in"} 
            }
            return jsonify(msg)
        except:
            db.session.rollback()
            msg = {"status" : { "type" : "failure" ,   "message" : "Error"}}
            return jsonify(msg)
    else:
        pass
        sc_ship = scShip.query.filter_by(id=int(ship_id)).first()
        # sc_soss = scSOS.query.filter_by(sc_ship_id=int(ship_id)).all()
        for item in sc_ship.sc_journeys:
            print('journey: 1')
            if item.enable:
                print('journey: 2')
                item.end_date = datetime.utcnow()
                item.enable = False
                try:
                    db.session.commit()
                    msg = {"status" : { "type" : "success" ,
                                "message" : "You logged in"} 
                        }
                    print('journey: 3')
                    # return jsonify(msg)S
                except:
                    db.session.rollback()
                    print('journey: 4')
                    msg = {"status" : { "type" : "failure" ,   "message" : "Error"}}
                    return jsonify(msg)
        msg = {"status" : { "type" : "failure" ,   "message" : "Error"}}
        print('journey: 5')
        return jsonify(msg)

from config import Config
import redis, json
from app.models import scBox
#rsconnect = redis.Redis(host=Config.redis_host, port=Config.redis_port, db=0, charset="utf-8", decode_responses=True)
# rsconnect = redis.StrictRedis(host=Config.redis_host, port=Config.redis_port, db=0, password='redis_seacombe',charset="utf-8", decode_responses=True)
def get_box_status():
    resp = []
    boxs = scBox.query.order_by(scBox.id.desc()).limit(100).all()
    for box in boxs:
        params = {}
        params['seacom_id'] = box.seacom_id
        key_update = 'seacom_'+box.seacom_id+'_update'
        # status = rsconnect.get(key_update)
        params['status'] = 'ON'
        params['message'] = 'N/A'
        # if status:
        #     params['status'] = 'ON'
        #     params['message'] = status
        # else:
        #     params['status'] = 'OFF'
        #     params['message'] = ''
        resp.append(params)
    
    return resp

@csrf.exempt
@api_blueprint.route('/boxs', methods=['GET','POST'],strict_slashes=False)
def boxs():
    data = request.values
    msg = []
    if "id" not in data or "token" not in data:
        msg = []
        pass
        return jsonify(msg)
    id = data['id']
    token = data['token']
    if not check_token(id, token):
        pass
        return jsonify(msg)
    resp  = get_box_status()
    return jsonify(resp)

@csrf.exempt
@api_blueprint.route('/photos', methods=['GET','POST'],strict_slashes=False)
def photos():
    data = request.values
    msg = []
    print('0')
    if "id" not in data or "token" not in data:
        msg = []
        pass
        return jsonify(msg)
    id = data['id']
    token = data['token']
    print('1')
    if not check_token(id, token):
        pass
        return jsonify(msg)
    print('2')
    if "journey_id" not in data:
        return jsonify(msg)
    print('3')
    from app.models import scJourney
    _points = []
    items = scJourney.query.filter_by(id = int(data['journey_id'])).all()
    if len(items) ==0:
        return jsonify(msg)
    # .first().sc_points
    # items
    import base64
    for item in items[0].sc_photos:
        params = {}
        params['id'] = item.id
        # params['base64string'] = item.get_image_real_path()
        params['longitude'] = '0'
        params['latitude'] = '0'
        image_path = item.get_image_real_path(64)
        if os.path.exists(image_path):
            with open(image_path, "rb") as image_file:
                encoded_string = base64.b64encode(image_file.read()).decode()
                params['base64string'] = encoded_string
                # b64encoded = base64.b64encode(img).decode('utf-8')
                # params['base64string'] = 'data:image/{};base64,{}'.format('jpeg', encoded_string)
            if item.sc_point:
                params['longitude'] = str(item.sc_point.longitude)
                params['latitude'] = str(item.sc_point.latitude)
            _points.append(params)
    print('4')
    return jsonify(_points)




        


    
    