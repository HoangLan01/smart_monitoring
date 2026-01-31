__author__ = 'osb holding jsc'
# from distutils.command.config import config
from email.policy import default
from mimetypes import init
import os, re, json
# import redis, json
from datetime import datetime, timedelta
import time
from decimal import Decimal
import urllib.parse

from flask import render_template, jsonify, request, redirect, url_for, make_response, send_file, flash, abort, Response
from flask_login import current_user, login_user, login_required, LoginManager, logout_user
from jinja2 import Template
from werkzeug.utils import secure_filename

from config import Config

#  for quick build seacpm app
from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, BooleanField, SubmitField, TextAreaField, SelectField, DateTimeField, DateField, FloatField, IntegerField
from wtforms import widgets, SelectMultipleField, HiddenField
from wtforms.validators import ValidationError, DataRequired, Email, EqualTo, Length, Regexp
from flask_wtf.file import FileField, FileAllowed, FileRequired
from flask_paginate import Pagination, get_page_args
import cv2
from geopy import distance
# from wtforms import MultipleFileField
class MultiCheckboxField(SelectMultipleField):
    widget = widgets.ListWidget(prefix_label=False)
    option_widget = widgets.CheckboxInput()
# end 

from app import app, db
@app.route('/', methods=['GET', 'POST'])
def index():
    if current_user.is_anonymous:
        return redirect(url_for('auth.login'))
    return render_template("index.html", title='Home Page')

from auth.models import User, Department
# @app.route('/upload', methods=['GET'])

@app.route('/addData', defaults={'user_id': 0}, methods=['GET'])
@app.route('/addData/<int:user_id>', methods=['GET'])
@login_required
def upload(user_id):
    user_id = int(user_id)
    if user_id >0:
        user_id = user_id
    elif 'user_id' in request.values:
        user_id = int(request.values['user_id'])
    else:
        user_id = current_user.id
    user = User.query.filter_by(id=user_id).first()
    users = User.query.order_by(User.id).all()
    depts = Department.query.order_by(Department.id).all()
    if not user:
        departments = current_user.department
        email = current_user.email
        user_id = current_user.id
    else:
        departments = user.department
        email = user.email
    # print(departments)
    from libs.disk import oDisk
    images = oDisk('faceid',id=user_id).getImages()
    if not departments:
        departments = Department.query.all()
    else:
        departments = [departments]
    return render_template('upload.html', departments=departments, email=email, user_id=user_id, images = images, users = users, depts = depts)

from app import csrf
import base64
from libs.queueUtils.queuetool import QueueTool

from libs.face_recognition.oFaceUtils import oImageFile
from libs.disk import oDisk



@csrf.exempt
@app.route('/addData', methods=['POST'])
def addData():
    print('addData')
    tmp_id = int(request.values['user_id'])
    user = User.query.filter_by(id=tmp_id).first()
    if user:
        user_id = user.id
    else:
        user_id = current_user.id
    user = User.query.filter_by(id=int(user_id)).first()
    if not user:
        jsonify({"result": False})
    # return "hello"
    email = user.email
    name = user.username
    # email = request.values['email']
    imgs = request.values['images']
    # department = request.values['department']
    # name = request.values['name']
    # phone = request.values['phone']
    queueTool = QueueTool()
    imgs = json.loads(imgs)
    has_face = False
    i_count = 0
    
    _disk = oDisk(dirs='faceid', id=user_id)
    _disk.cleanDirs()
    if len(imgs)>0:
        for img in imgs:
            if i_count > 8:
                break
            path = os.path.join('app/static/uploads/faces/knowns/', str(user.id) + '.jpg')
            _img = oImageFile(b64image=img)
            # _img.file_io.save('test.png')
            print('sample', _img.sample, _img.id, len(_img.sample), len(img))
            if _img.sample is not None:
                _disk.getSequence(new=True)
                _disk.save(body=_img.file_io.getvalue())
                resp = _disk.addSample(_img.sample)
                print(resp, user_id)
                has_face = True
    return jsonify({"result": has_face})

from app.forms import EmptyForm
from app.decorators import admin_required, permission_required

@app.route('/training', methods=['GET', 'POST'])
@login_required
@admin_required
def training():
    form = EmptyForm()
    form.submit.label.text = 'Train'
    if form.validate_on_submit():
        from libs.disk import oDisk
        from libs.face_recognition.oFaceUtils import FaceRecognizer
        oDisk(dirs='faceid').train()
        FaceRecognizer().reload()
        # train_from_db128()
        return redirect(url_for('index'))
    return render_template('training.html', form=form)

@app.route('/attendances', methods=['GET', 'POST'])
@login_required
def attendances():
    # if not current_user.is_administrator():
    #     return redirect(url_for('attendance', user_id=current_user.id))
    # get current day
    from time import time
    event_time = datetime.utcnow().timestamp()
    ts = time()
    utc_offset = (datetime.fromtimestamp(ts) - datetime.utcfromtimestamp(ts)).total_seconds()
    date = datetime.fromtimestamp(float(event_time) + utc_offset)
    yyyymmdd = date.strftime("%Y%m%d")

    page = request.args.get('page', 1, type=int)
    per_page = app.config['ITEMS_PER_PAGE']
    users = db.session.query(User).filter(User.confirmed == True).order_by(User.id.asc()).paginate(page, app.config[
        'ITEMS_PER_PAGE'], False)
    total = users.total
    pagination = Pagination(page=page, per_page=per_page, total=total, css_framework='bootstrap4')
    return render_template("attendances.html", title='Home Page',
                           users=users.items, pagination=pagination, yyyymmdd=yyyymmdd, user=current_user)

from app.forms import PunchInOut
from app.models import emp_event, emp_record, emp_visitor, emp_visitor_event
from app.models import OTT_Notify


@app.route('/attendance/<user_id>', methods=['GET', 'POST'])
@login_required
def attendance(user_id):
    notification = []
    user_id = int(user_id)
    user = User.query.filter_by(id=user_id).first()
    if user.emp_records.count()>0:
        if not user.emp_records.first().getStatus() and current_user.id != user.id:
            return redirect(url_for('faceid_user_id', user_id=user.id))
    else:
        if current_user.id != user.id:
            return redirect(url_for('faceid_user_id', user_id=user.id))
    # prepare string for punch in out
    from time import strftime, gmtime, time
    event_time = datetime.utcnow().timestamp()
    ts = time()
    utc_offset = (datetime.fromtimestamp(ts) - datetime.utcfromtimestamp(ts)).total_seconds()
    date = datetime.fromtimestamp(float(event_time) + utc_offset)
    yyyymmdd = date.strftime("%Y%m%d")
    emp_id_index = str(user_id) + '.' + yyyymmdd
    record = db.session.query(emp_record).filter(emp_record.emp_id_index == emp_id_index).first()
    form = PunchInOut()
    if form.validate_on_submit():
        if form.IN.data:
            event = emp_event(emp_id=user.id, device='web')
            db.session.add(event)
            db.session.commit()
            if record:
                if record.status == 'OUT':
                    if user.department and user.department.telegram_group:
                        ott = OTT_Notify(user_id=user.id, type='IN', sent_to=user.department.telegram_group)
                        db.session.add(ott)
                        db.session.commit()
                record.punchInOut(emp_id=user.id, set_status='IN')
                db.session.commit()
            else:
                record = emp_record(emp_id=user.id, set_status='IN')
                db.session.add(record)

                if user.department and user.department.telegram_group:
                    ott = OTT_Notify(user_id=user.id, type='IN', sent_to=user.department.telegram_group)
                    db.session.add(ott)
                    db.session.commit()
            db.session.commit()
            pass
        if form.OUT.data:
            event = emp_event(emp_id=user.id, device='web')
            db.session.add(event)
            db.session.commit()
            # if record.status == 'OUT':
            if user.department and user.department.telegram_group:
                ott = OTT_Notify(user_id=user.id, type='OUT', sent_to=user.department.telegram_group)
                db.session.add(ott)
                db.session.commit()
            if record:
                record.punchInOut(emp_id=user.id, set_status='OUT')
                db.session.commit()
            else:
                record = emp_record(emp_id=user.id, set_status='OUT')
                db.session.add(record)
                db.session.commit()
            db.session.commit()
            pass
        if form.PING.data:
            event = emp_event(emp_id=user.id, device='web')
            db.session.add(event)
            db.session.commit()
            if record:
                record.punchInOut(emp_id=user.id)
                db.session.commit()
            else:
                if user.department and user.department.telegram_group:
                    ott = OTT_Notify(user_id=user.id, type='IN', sent_to=user.department.telegram_group)
                    db.session.add(ott)
                    db.session.commit()
                record = emp_record(emp_id=user.id)
                db.session.add(record)
                db.session.commit()
            db.session.commit()
            pass
        pass
    if user.emp_records.first():
        if user.emp_records.first().getStatus() == 'IN':
            del form.IN
        if user.emp_records.first().getStatus() == 'OUT':
            del form.OUT
        record = db.session.query(emp_record).filter(emp_record.emp_id_index == emp_id_index).first()
        if record:
            ts = time()
            utc_offset = Decimal((datetime.fromtimestamp(ts) - datetime.utcfromtimestamp(ts)).total_seconds())
            notification.append(f'Your status: {record.status}')
            notification.append('First check-in: {}, Last check-out: {}, Work-time: {}s'.format(
                datetime.fromtimestamp(record.event_start + utc_offset).strftime('%H:%M:%S'),
                datetime.fromtimestamp(record.latest_event_time + utc_offset).strftime('%H:%M:%S'),
                strftime('%H:%M:%S', gmtime(record.event_length))))
    # Attendence history
    weekDays = ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday")
    ts = time()
    tsoneday = 24 * 60 * 60
    attends = {}
    emp_id = user_id
    _day = datetime.fromtimestamp(ts)
    for i in range(_day.weekday(), -1, -1):
        _day = datetime.fromtimestamp(ts)
        yyyymmdd = _day.strftime("%Y%m%d")
        emp_id_index = str(emp_id) + '.' + yyyymmdd
        emp_attend = db.session.query(emp_record).filter(emp_record.emp_id_index == emp_id_index).first()
        if emp_attend:
            temp = emp_attend.getProgress(emp_id=emp_id, yyyymmdd=yyyymmdd)
            if temp < 10:
                temp = 10
            attends[(weekDays[_day.weekday()] + ' (' + _day.strftime("%d-%m-%Y") + ')')] = temp
        else:
            attends[(weekDays[_day.weekday()] + ' (' + _day.strftime("%d-%m-%Y") + ')')] = 0
        ts = ts - tsoneday
    for i in range(7):
        _day = datetime.fromtimestamp(ts)
        yyyymmdd = _day.strftime("%Y%m%d")
        emp_id_index = str(emp_id) + '.' + yyyymmdd
        emp_attend = db.session.query(emp_record).filter(emp_record.emp_id_index == emp_id_index).first()
        if emp_attend:
            attends[(weekDays[_day.weekday()] + ' (' + _day.strftime("%d-%m-%Y") + ')')] = emp_attend.getProgress(
                emp_id=emp_id, yyyymmdd=yyyymmdd)
        else:
            attends[(weekDays[_day.weekday()] + ' (' + _day.strftime("%d-%m-%Y") + ')')] = 0
        ts = ts - tsoneday
        pass

    return render_template("attendance.html", form=form, attends=attends, user=user, notification=notification)
    # return render_template("attendance.html",form=form, date=None)

from app.forms import FaceIdForm
@app.route('/faceid', methods=['GET', 'POST'])
def faceid():
    form = FaceIdForm()
    members = User.query.filter_by(confirmed=True).all()
    form.user_id.choices = [(g.id, g.username) for g in members]
    if form.validate_on_submit():
        return redirect(url_for('faceid_user_id', user_id=form.user_id.data))
    if current_user:
        print('login')
        if current_user.is_authenticated:
            form.user_id.data = current_user.id
    departments = Department.query.all()
    return render_template('faceid.html', form=form, departments=departments)

@csrf.exempt
@app.route('/faceid/<user_id>', methods=['GET', 'POST'])
def faceid_user_id(user_id):
    if not User.query.filter_by(id=int(user_id)).first():
        return redirect(url_for('faceid'))
    if request.method == 'POST':
        u = User.query.filter_by(id=int(user_id)).first()
        username = u.username
        result = False
        error_code = 0
        description = ''
        image = ''
        image_string = request.values['image']
        cmd = request.values['cmd']
        print(cmd)
        # face_128s = face_encoding128.query.filter_by(user_id=user_id).all()
        # 
        face_128s = None
        print(user_id)
        try:
            _img = oImageFile(b64image=image_string)
            # _img.file_io.save('test.png')
            # print('sample', _img.sample, _img.id, len(_img.sample), len(image_string))
            # print(user_id, _img.id, type(user_id), type(_img.id))
            if _img.id == u.id:
                description = 'Success. ID: {} - {:.2%}'.format(_img.id, _img.prop)
                print(description)
                from time import time
                event_time = datetime.utcnow().timestamp()
                ts = time()
                utc_offset = (datetime.fromtimestamp(ts) - datetime.utcfromtimestamp(ts)).total_seconds()
                date = datetime.fromtimestamp(float(event_time) + utc_offset)
                yyyymmdd = date.strftime("%Y%m%d")
                emp_id_index = str(u.id) + '.' + yyyymmdd
                file_name = yyyymmdd + '_' + str(u.id)
                record = db.session.query(emp_record).filter(emp_record.emp_id_index == emp_id_index).first()
                _file = oDisk('logs').save(body=_img.file_io.getvalue(),format='png',seq=file_name)

                top, right, bottom, left = _img.max_face
                tmp_img = _img.cv2image
                font = cv2.FONT_HERSHEY_DUPLEX
                cv2.putText(tmp_img, 'ID: {} - {:.2%}'.format(_img.id, _img.prop), (left, top), font, 1, (255, 255, 0), 1)
                pt1 = (int(left), int(top))
                pt2 = (int(right), int(bottom))
                cv2.rectangle(tmp_img, pt1, pt2, (0, 255 ,0), 2)
                tmp_img_str = base64.b64encode(cv2.imencode('.jpeg', tmp_img)[1].tobytes()).decode()
                # -------------------------------------
                if cmd == 'IN':
                    event = emp_event(emp_id=u.id, device='web')
                    db.session.add(event)
                    db.session.commit()
                    if record:
                        if record.status == 'OUT':
                            if u.department.telegram_group:
                                ott = OTT_Notify(user_id=u.id, type='IN',
                                                    sent_to=u.department.telegram_group)
                                db.session.add(ott)
                                db.session.commit()
                        record.punchInOut(emp_id=u.id, set_status='IN')
                    else:
                        record = emp_record(emp_id=u.id, set_status='IN')
                        db.session.add(record)
                        if u.department.telegram_group:
                            ott = OTT_Notify(user_id=u.id, type='IN', sent_to=u.department.telegram_group)
                            db.session.add(ott)
                            db.session.commit()
                    db.session.commit()
                    pass
                if cmd == 'OUT':
                    event = emp_event(emp_id=u.id, device='web')
                    db.session.add(event)
                    db.session.commit()
                    # if record.status == 'OUT':
                    if u.department.telegram_group:
                        ott = OTT_Notify(user_id=u.id, type='OUT', sent_to=u.department.telegram_group)
                        db.session.add(ott)
                        db.session.commit()
                    if record:
                        record.punchInOut(emp_id=u.id, set_status='OUT')
                    else:
                        record = emp_record(emp_id=u.id, set_status='OUT')
                        db.session.add(record)
                    db.session.commit()
                    pass
                if cmd == 'PING':
                    event = emp_event(emp_id=u.id, device='web')
                    db.session.add(event)
                    db.session.commit()
                    if record:
                        record.punchInOut(emp_id=u.id)
                        db.session.commit()
                    else:
                        if u.department.telegram_group:
                            ott = OTT_Notify(user_id=u.id, type='IN', sent_to=u.department.telegram_group)
                            db.session.add(ott)
                            db.session.commit()
                        record = emp_record(emp_id=u.id)
                        db.session.add(record)
                    db.session.commit()
                    pass
                pass
                # ---------------------------------------------------
                error_code = 0
                result = True
                return jsonify({
                    'username': username,
                    'result': result,
                    'error_code': error_code,
                    'description': description,
                    'image': tmp_img_str
                })
            else:
                error_code = 1
                description = 'Failure'
                return jsonify({
                    'username': username,
                    'result': result,
                    'error_code': error_code,
                    'description': description,
                    'image': _img.b64image
                })
                pass
        except Exception as e:
            if hasattr(e, 'message'):
                t_msg = e.message
            else:
                t_msg = str(e)
            error_code = 4
            description = 'Can not read image. Error: {}'.format(t_msg)
            return jsonify({
                'username': username,
                'result': result,
                'error_code': error_code,
                'description': description,
                'image': image
            })
    user_id = int(user_id)
    user = User.query.filter_by(id=user_id).first()
    str_cmd = 'Check'
    if user.emp_records.first():
        if user.emp_records.first().getStatus() == 'IN':
            print('IN -> PING or OUT')
            str_cmd = 'OUT'
        if user.emp_records.first().getStatus() == 'OUT':
            print('OUT -> PING or IN')
            str_cmd = 'IN'
    else:
        str_cmd = 'CHECK'
    return render_template('faceid_user_id.html', str_cmd=str_cmd, user=user)

@app.route('/camera', methods=('GET', 'POST'))
@login_required
@admin_required
def camera():
    return render_template('camera.html')

from time import time
temp_id = None
latest_event_time = None
@csrf.exempt
@app.route('/queue', methods=['POST'])
@login_required
def queue():
    params = {}
    params['name'] = ''
    params['html'] = ''
    params['html2'] = ''
    record = emp_record.query.order_by(emp_record.latest_event_time.desc()).limit(1).first()
    if record:
        global latest_event_time
        print('==============', latest_event_time)
        print('**************', record.latest_event_time)
        if latest_event_time == record.latest_event_time:
            return jsonify(params)
        else:
            latest_event_time = record.latest_event_time
        latest_event_time = record.latest_event_time
        global temp_id
        params['name'] = record.member.username if record.member else 'Unknown'
        dept = record.member.department.name if record.member else 'Unknown'
        ts = time()
        event_time = record.latest_event_time
        utc_offset = (datetime.fromtimestamp(ts) - datetime.utcfromtimestamp(ts)).total_seconds()
        date = datetime.fromtimestamp(float(event_time) + utc_offset)
        event_time = date.strftime("%H:%I:%S %Y/%m/%d")
        yyyymmdd = date.strftime("%Y%m%d")
        print((yyyymmdd, record.emp_id))
        file_name = yyyymmdd + '_' + str(record.emp_id)
        img = oDisk('logs').read(format='png',seq=file_name)
        img_url = 'data:image/png;base64,' + base64.b64encode(img).decode()
        if temp_id is None or temp_id != record.emp_id:
            x_str = '''<div class="media border p-3">
                <img src="{}"alt=""
                class="mr-3 mt-3 rounded" style="width:60px;">
                <div class="media-body">
                <h6>{} <br><small><i>{}</i></small></h6>
                <p><small>On {}</small></p>
                </div>
                </div>'''.format(img_url, params['name'], dept, event_time)
            params['html2'] = x_str
            temp_id = record.emp_id
            return jsonify(params)
    return jsonify(params)

@app.route('/cam_remote', methods=('GET', 'POST'))
def cam_remote():
    queueTool = QueueTool()
    queueTool.queue_receive_cam_remote()
    params = []
    answer_cam_remote = QueueTool.answer_cam_remote
    QueueTool.answer_cam_remote = None
    if not answer_cam_remote:
        return jsonify(params)
    else:
        # print(answer_cam_remote)
        data = json.loads(str(answer_cam_remote.decode()))
        for cam in data:
            frame_url = 'data:image/png;base64,' + cam['frame']
            params.append({
                "cam_id": cam['cam_id'],
                "frame": frame_url
            })
        return jsonify(params)

@app.route('/check-in', methods=['POST'])
@csrf.exempt
def check_in():
    response = {
        'image': '',
    }
    b64image = request.values['imageBase64'].split(',')[1]
    response['image'] = b64image
    try:
        _img = oImageFile(b64image=b64image)
        # _img.file_io.save('test.png')
        # print('sample', _img.sample, _img.id, len(_img.sample), len(image_string))
        # print(user_id, _img.id, type(user_id), type(_img.id))
        if _img.id is not None:
            u = User.query.filter_by(id=int(_img.id)).first()
            description = 'Success. ID: {} - {:.2%}'.format(_img.id, _img.prop)
            print(description)
            from time import time
            event_time = datetime.utcnow().timestamp()
            ts = time()
            utc_offset = (datetime.fromtimestamp(ts) - datetime.utcfromtimestamp(ts)).total_seconds()
            date = datetime.fromtimestamp(float(event_time) + utc_offset)
            yyyymmdd = date.strftime("%Y%m%d")
            emp_id_index = str(u.id) + '.' + yyyymmdd
            file_name = yyyymmdd + '_' + str(u.id)
            record = db.session.query(emp_record).filter(emp_record.emp_id_index == emp_id_index).first()
            _file = oDisk('logs').save(body=_img.file_io.getvalue(),format='png',seq=file_name)
            top, right, bottom, left = _img.max_face
            tmp_img = _img.cv2image
            font = cv2.FONT_HERSHEY_DUPLEX
            cv2.putText(tmp_img, '{} - {:.2%}'.format(u.username, _img.prop), (left, top), font, 1, (255, 255, 0), 1)
            pt1 = (int(left), int(top))
            pt2 = (int(right), int(bottom))
            cv2.rectangle(tmp_img, pt1, pt2, (0, 255 ,0), 2)
            tmp_img_str = base64.b64encode(cv2.imencode('.jpeg', tmp_img)[1].tobytes()).decode()
            response['image'] = tmp_img_str
            # -------------------------------------
            cmd = 'IN'
            if cmd == 'IN':
                event = emp_event(emp_id=u.id, device='web')
                db.session.add(event)
                db.session.commit()
                if record:
                    if record.status == 'OUT':
                        if u.department.telegram_group:
                            ott = OTT_Notify(user_id=u.id, type='IN',
                                                sent_to=u.department.telegram_group)
                            db.session.add(ott)
                            db.session.commit()
                    record.punchInOut(emp_id=u.id, set_status='IN')
                else:
                    record = emp_record(emp_id=u.id, set_status='IN')
                    db.session.add(record)
                    if u.department.telegram_group:
                        ott = OTT_Notify(user_id=u.id, type='IN', sent_to=u.department.telegram_group)
                        db.session.add(ott)
                        db.session.commit()
                db.session.commit()
                pass
            if cmd == 'OUT':
                event = emp_event(emp_id=u.id, device='web')
                db.session.add(event)
                db.session.commit()
                # if record.status == 'OUT':
                if u.department.telegram_group:
                    ott = OTT_Notify(user_id=u.id, type='OUT', sent_to=u.department.telegram_group)
                    db.session.add(ott)
                    db.session.commit()
                if record:
                    record.punchInOut(emp_id=u.id, set_status='OUT')
                else:
                    record = emp_record(emp_id=u.id, set_status='OUT')
                    db.session.add(record)
                db.session.commit()
                pass
            if cmd == 'PING':
                event = emp_event(emp_id=u.id, device='web')
                db.session.add(event)
                db.session.commit()
                if record:
                    record.punchInOut(emp_id=u.id)
                    db.session.commit()
                else:
                    if u.department.telegram_group:
                        ott = OTT_Notify(user_id=u.id, type='IN', sent_to=u.department.telegram_group)
                        db.session.add(ott)
                        db.session.commit()
                    record = emp_record(emp_id=u.id)
                    db.session.add(record)
                db.session.commit()
                pass
            pass
            # ---------------------------------------------------
    except Exception as e:
        pass
    return jsonify(response)


@app.route('/visitors', methods=['GET', 'POST'])
@login_required
@admin_required
def visitors():
    page = request.args.get('page', 1, type=int)
    per_page = app.config['ITEMS_PER_PAGE']

    visitors = emp_visitor.query.order_by(emp_visitor.id.asc()).paginate(page, app.config['ITEMS_PER_PAGE'], False)
    total = visitors.total
    pagination = Pagination(page=page, per_page=per_page, total=total, css_framework='bootstrap4')
    return render_template('visitors.html', pagination=pagination, visitors=visitors.items)


from app.forms import VisitorForm


@app.route('/visitor/<int:visitor_id>', methods=['GET', 'POST'])
@login_required
@admin_required
def visitor(visitor_id):
    form = VisitorForm()
    vt = None
    list_visitor_events = None
    pagination = None
    if int(visitor_id) != 0:
        vt = emp_visitor.query.filter_by(id=visitor_id).first()
        page = request.args.get('page', 1, type=int)
        per_page = app.config['ITEMS_PER_PAGE']
        list_visitor_events = vt.emp_visitor_events.order_by(emp_visitor_event.start_time.desc()).paginate(page,
                                                                                                           app.config[
                                                                                                               'ITEMS_PER_PAGE'],
                                                                                                           False)
        total = list_visitor_events.total
        pagination = Pagination(page=page, per_page=per_page, total=total, css_framework='bootstrap4')
        if form.validate_on_submit():
            vt.name = form.name.data
            vt.company = form.company.data
            vt.id_card = form.id_card.data
            vt.phone = form.phone.data
            vt.vip = form.vip.data
            db.session.commit()
            # return redirect(url_for('visitor', visitor_id=visitor_id))
        form.name.data = vt.name
        form.id_card.data = vt.id_card
        form.company.data = vt.company
        form.vip.data = vt.vip
        form.phone.data = vt.phone
    if int(visitor_id) == 0:
        if form.validate_on_submit():
            name = form.name.data
            company = form.company.data
            id_card = form.id_card.data
            phone = form.phone.data
            vip = form.vip.data
            new_visitor = emp_visitor(name=name, company=company, id_card=id_card, phone=phone, vip=vip)
            db.session.add(new_visitor)
            db.session.commit()
            visitor_id = new_visitor.id
            if 'face128id' in request.values:
                face128id = request.values['face128id']
                f128 = face_encoding128.query.filter_by(id=face128id).first()
                if f128:
                    f128.visitor_id = visitor_id
                    db.session.commit()
            return redirect(url_for('visitor', visitor_id=visitor_id))
        return render_template('add_visitor.html', form=form)
    return render_template('visitor.html', vt=vt, form=form, list_visitor_events=list_visitor_events.items,
                           pagination=pagination)


from app.forms import VisitorEventForm
from app.models import emp_visitor_event


@app.route('/visitor_event/<visitor_id>', methods=['GET', 'POST'])
@login_required
@admin_required
def visitor_event(visitor_id):
    if 'event_id' not in request.values:
        return redirect(url_for('visitors_book'))
    form = VisitorEventForm()
    users = User.query.all()
    visitors = emp_visitor.query.all()
    form.user_id.choices = [(g.id, g.username) for g in users]
    form.visitor.choices = [(g.id, g.name + ' ('+g.company+')') for g in visitors]
    vt = emp_visitor.query.filter_by(id=visitor_id).first()
    try:
        event_id = int(request.values['event_id'])
    except:
        return redirect(url_for('visitors_book'))
    if event_id != 0:
        current_visitor_event = emp_visitor_event.query.filter_by(id=event_id).first()
        if form.validate_on_submit():
            current_visitor_event.user_id = form.user_id.data
            current_visitor_event.content = form.content.data
            current_visitor_event.note = form.note.data
            current_visitor_event.start_time = form.start_time.data
            current_visitor_event.end_time = form.end_time.data
            db.session.commit()
            return redirect(url_for('visitor', visitor_id=visitor_id))
        form.user_id.data = current_visitor_event.user_id
        form.content.data = current_visitor_event.content
        form.note.data = current_visitor_event.note
        form.start_time.data = current_visitor_event.start_time
        form.end_time.data = current_visitor_event.end_time
        form.visitor.data = current_visitor_event.emp_visitor_id
    else:
        if form.validate_on_submit():
            user_id = form.user_id.data
            content = form.content.data
            note = form.note.data
            start_time = form.start_time.data
            end_time = form.end_time.data
            new_visitor_event = emp_visitor_event(emp_visitor_id=visitor_id, user_id=user_id, content=content,
                                                  note=note, start_time=start_time, end_time=end_time)
            db.session.add(new_visitor_event)
            db.session.commit()
            return redirect(url_for('visitor', visitor_id=visitor_id))
        form.visitor.data = int(visitor_id)
        from time import time
        event_time = datetime.utcnow().timestamp()
        ts = time()
        utc_offset = (datetime.fromtimestamp(ts) - datetime.utcfromtimestamp(ts)).total_seconds()
        date = datetime.fromtimestamp(float(event_time) + utc_offset)
        form.start_time.data = date.strftime("%d-%m-%Y %H:%M:%S")
        form.end_time.data = date.strftime("%d-%m-%Y")
    return render_template('visitor_event.html', form=form, vt=vt)


@app.route('/visitors_book', methods=['GET', 'POST'])
@login_required
@admin_required
def visitors_book():
    page = request.args.get('page', 1, type=int)
    per_page = app.config['ITEMS_PER_PAGE']
    list_visitor_events = emp_visitor_event.query.order_by(emp_visitor_event.start_time.desc()).paginate(page,
                                                                                                         app.config[
                                                                                                             'ITEMS_PER_PAGE'],
                                                                                                         False)
    total = list_visitor_events.total
    pagination = Pagination(page=page, per_page=per_page, total=total, css_framework='bootstrap4')
    from app.models import emp_visitor
    visitors = emp_visitor.query.all()
    return render_template('visitors_book.html', list_visitor_events=list_visitor_events.items, pagination=pagination,visitors=visitors)


_url_omap = ''
# https://tile.openstreetmap.org/{z}/{x}/{y}.png
# https://server.arcgisonline.com/ArcGIS/rest/services/Ocean_Basemap/MapServer/tile/{Z}/{Y}/{X}

# url_omap = 'https://tile.openstreetmap.org/'

_url_map_openstreetmap = 'https://tile.openstreetmap.org/'
# _url_map_arcgisonline = 'https://server.arcgisonline.com/ArcGIS/rest/services/Ocean_Basemap/MapServer/tile/'
import urllib.parse
_urls = urllib.parse.urlsplit(_url_map_openstreetmap)
url_map_openstreetmap = _urls.scheme+'://'+_urls.netloc

# _urls = urllib.parse.urlsplit(_url_map_arcgisonline)
# url_map_arcgisonline = _urls.scheme+'://'+_urls.netloc


_map_str = """
        <script src="{{leafletjs}}"></script>
        <script>
    var OpenStreetMap = L.tileLayer('"""+url_map_openstreetmap+"""/{z}/{x}/{y}.png', {attribution: '&copy; oMap teams'});
	var map = L.map('map', {
		center: [{{center_lt}},{{center_lg}}],
		zoom: 8,
		layers: [OpenStreetMap]
	});
	var baseLayers = {
		"OpenStreetMap": OpenStreetMap
	};
	L.control.layers(baseLayers).addTo(map);
        {{sc_js }}
        </script>
    """

@app.route('/lives', methods=['GET', 'POST'])
def lives():
    from libs.cloudCameras.mgFiles import mgCompanyFind, mgCompanyInformations, mgGetLastInfor, mgAisInformations
    from libs.cloudCameras.functions import getPermissions
    allow_topics = getPermissions(current_user.username)
    # current_user
    LastInfors = mgGetLastInfor()
    _template = Template(_map_str)
    leafletjs = url_for('static', filename='leaflet/leaflet.js')
    center_lt = 16.7806659
    center_lg = 108.9448516
    sc_js = ''
    for LastInfor in LastInfors:
        if LastInfor[2]=='gnss' and  LastInfor[0] in allow_topics:
            center_lt = LastInfor[4]
            center_lg = LastInfor[5]
            sc_js += '''
                var lt = String({});
                var lg = String({});
                var vessel_{}_{} = L.marker([parseFloat(lt), parseFloat(lg)]).addTo(map).bindPopup("<b>MMSI: {}</b><br/>{}<br/>EW: {}<br/>NS: {}<br/>cog: {}<br/>spd: {}<br/>date: {}<br/>time: {}");
            '''.format(LastInfor[4], LastInfor[5], LastInfor[0], LastInfor[1], LastInfor[1], LastInfor[0],LastInfor[6], LastInfor[7], LastInfor[8], LastInfor[9], LastInfor[10], LastInfor[11])
            pass
    sc_scripts = _template.render(leafletjs = leafletjs, center_lt = center_lt, center_lg=center_lg, sc_js= sc_js)
    AisInformations = mgAisInformations()
    return render_template("lives.html", title='cloudCamera Lives', LastInfors=LastInfors,sc_scripts=sc_scripts, allow_topics = allow_topics, AisInformations = AisInformations)

@app.route('/live/',defaults={'pars': ''}, methods=['GET', 'POST'])
@app.route('/live/<path:pars>', methods=['GET', 'POST'])
def live(pars):
    from libs.cloudCameras.mgFiles import mgCompanyFind, mgCompanyInformations, mgGetLastInfor, mgGnssRoute, mgAisInformations
    from libs.cloudCameras.functions import getPermissions
    allow_topics = getPermissions(current_user.username)
    params = str(pars).split('/')
    name = None
    mmsi = None
    try:
        if len(params)==2:
            name = str(params[0])
            mmsi = int(params[1])
        elif len(params)==1:
            name = str(params[0])
    except:
        pass
    LastInfors = mgGetLastInfor(name=name, mmsi = mmsi)
    _template = Template(_map_str)
    leafletjs = url_for('static', filename='leaflet/leaflet.js')
    center_lt = 16.7806659
    center_lg = 108.9448516

    str_routers = ''
    # mgGnssRoute

    sc_js = ''
    for LastInfor in LastInfors:
        if LastInfor[2]=='gnss':
            center_lt = LastInfor[4]
            center_lg = LastInfor[5]
            sc_js += '''
                var lt = String({});
                var lg = String({});
                var vessel_{}_{} = L.marker([parseFloat(lt), parseFloat(lg)]).addTo(map).bindPopup("<b>MMSI: {}</b><br/>{}<br/>EW: {}<br/>NS: {}<br/>cog: {}<br/>spd: {}<br/>date: {}<br/>time: {}");
            '''.format(LastInfor[4], LastInfor[5], LastInfor[0], LastInfor[1], LastInfor[1], LastInfor[0],LastInfor[6], LastInfor[7], LastInfor[8], LastInfor[9], LastInfor[10], LastInfor[11])
            latlngs = mgGnssRoute(name=LastInfor[0], mmsi=LastInfor[1])
            # print(latlngs,LastInfor[0], LastInfor[1], type(LastInfor[1]))
            _latlngs = []
            if len(latlngs)>0:
                for latlng in latlngs:
                    _latlngs.append('[parseFloat('+str(latlng[3]['lat'])+'),parseFloat('+str(latlng[3]['lon'])+')]')
                str_latlngs = '['+','.join(_latlngs)+']'
                coordinates_from = [latlngs[0][3]['lat'], latlngs[0][3]['lon']]
                latlngs = list(reversed(latlngs))
                coordinates_to = [latlngs[0][3]['lat'], latlngs[0][3]['lon']]
                distance_geopy = round(distance.distance(coordinates_from, coordinates_to).km,2)
                str_label = '<b>{}</b><br>distance: {} km'.format(LastInfor[0],distance_geopy)

                # print(str_latlngs)
                sc_js += '''
                    var marker = new L.marker([{}, {}], {}); //opacity may be set to zero
                    marker.bindTooltip("{}", {});
                    marker.addTo(map);
                    var latlngs_{} = {};
                    var polyline_{} = L.polyline(latlngs_{}).addTo(map);
                '''.format(latlngs[0][3]['lat'],latlngs[0][3]['lon'],'{ opacity: 0.01 }',str_label, '{permanent: true, className: "my-label", offset: [32, 32] }', LastInfor[1], str_latlngs, LastInfor[1], LastInfor[1])
                # print(sc_js)
            pass
    sc_scripts = _template.render(leafletjs = leafletjs, center_lt = center_lt, center_lg=center_lg, sc_js= sc_js)
    AisInformations = mgAisInformations()
    return render_template("live.html", title='cloudCamera Live name: '+ str(name)+' mmsi: '+str(mmsi), LastInfors=LastInfors,sc_scripts=sc_scripts, allow_topics = allow_topics, AisInformations = AisInformations)

from libs.functions import name_to_unique, DateFormatIso8601
@app.route('/live_update', methods=('GET', 'POST'))
def live_update():
    from libs.cloudCameras.mgFiles import mgCompanyFind, mgCompanyInformations, mgGetLastInfor
    params = {}
    LastInfors = mgGetLastInfor()
    strHtml = ''
    topics = []
    for LastInfor in LastInfors:
        if LastInfor[0] not in topics:
            topics.append(LastInfor[0])
    for topic in topics:
        mmsis = []
        for LastInfor in LastInfors:
            if LastInfor[1] not in mmsis:
                mmsis.append(LastInfor[1])
        for mmsi in mmsis:
            strHtml = ''
            for LastInfor in LastInfors:
                if LastInfor[0] == topic and LastInfor[1]==mmsi:
                    if LastInfor[2]!='gnss':
                        strHtml += '''
                            <div class="col-md-6">
                            <b>{}</b>&nbsp;{}<br>
                            <img src="{}" width="100%" style="width:100%;margin-left:0px;">
                            </div>
                        '''.format(LastInfor[2],(DateFormatIso8601().strptime(LastInfor[4]['date']) + timedelta(hours=7)).strftime("%Y-%m-%d %H:%M:%S"), url_for('image_img', id = LastInfor[3] ))
                    if LastInfor[2]=='gnss':
                        params['vessel_'+str(topic)+'_'+str(mmsi)] = str(LastInfor[4])+','+str(LastInfor[5])+','+str(LastInfor[0])+','+str(LastInfor[1])+','+str(LastInfor[2])+','+','+str(LastInfor[6])+','+str(LastInfor[7])+','+str(LastInfor[8])+','+str(LastInfor[9])+','+(DateFormatIso8601().strptime(LastInfor[10]+LastInfor[11]) + timedelta(hours=7)).strftime("%Y-%m-%d %H:%M:%S")
                        # event['EW'], event['NS'], event['cog'], event['spd']
                        pass
                else:
                    pass
            params['camera_liveupdate_'+str(topic)+'_'+str(mmsi)] = strHtml

    # for LastInfor in LastInfors:
    #     if LastInfor[2]!='gnss':
    #         strHtml += '''
    #             <div class="col-md-6">
    #             <b>{}</b>:&nbsp;{}:&nbsp;{}<hr>
    #             <img src="{}" width="100%" style="width:100%;margin-left:0px;">
    #             </div>
    #         '''.format(LastInfor[0], LastInfor[1], LastInfor[2], url_for('image_img', id = LastInfor[3] ))
    #     else:
    #         pass
    # params['html'] = strHtml
    return jsonify(params)

@app.route('/journey', methods=['GET', 'POST'])
def journey():
    from libs.cloudCameras.mgFiles import mgCompanyFind, mgCompanyInformations, mgGetLastInfor, mgGetMetaInfors, mgGetSosInfors
    from libs.cloudCameras.functions import getPermissions
    allow_topics = getPermissions(current_user.username)
    LastInfors = mgGetMetaInfors()
    _template = Template(_map_str)
    leafletjs = url_for('static', filename='leaflet/leaflet.js')
    center_lt = 16.7806659
    center_lg = 108.9448516
    sc_js = ''
    sc_scripts = _template.render(leafletjs = leafletjs, center_lt = center_lt, center_lg=center_lg, sc_js= sc_js)
    return render_template("journey.html", title='journey', LastInfors=LastInfors,sc_scripts=sc_scripts, allow_topics = allow_topics)

@app.route('/sos', methods=['GET', 'POST'])
def sos():
    from libs.cloudCameras.mgFiles import mgCompanyFind, mgCompanyInformations, mgGetLastInfor, mgGetMetaInfors, mgGetSosInfors
    from libs.cloudCameras.functions import getPermissions
    allow_topics = getPermissions(current_user.username)
    LastInfors = mgGetSosInfors()
    _template = Template(_map_str)
    leafletjs = url_for('static', filename='leaflet/leaflet.js')
    center_lt = 16.7806659
    center_lg = 108.9448516
    sc_js = ''
    sc_scripts = _template.render(leafletjs = leafletjs, center_lt = center_lt, center_lg=center_lg, sc_js= sc_js)
    return render_template("sos.html", title='sos', LastInfors=LastInfors,sc_scripts=sc_scripts, allow_topics = allow_topics)


@app.route('/kingsat', methods=['GET', 'POST'])
def kingsat():
    from libs.kingsat import mgGetKingsatInfors
    LastInfors = mgGetKingsatInfors()
    print(LastInfors.keys())
    _template = Template(_map_str)
    leafletjs = url_for('static', filename='leaflet/leaflet.js')
    center_lt = 16.7806659
    center_lg = 108.9448516
    sc_js = ''
    sc_scripts = _template.render(leafletjs = leafletjs, center_lt = center_lt, center_lg=center_lg, sc_js= sc_js)
    return render_template("kingsat.html", title='journey', LastInfors=LastInfors,sc_scripts=sc_scripts)


@app.route('/image_img/<int:id>', methods=['GET', 'POST'])
def image_img(id):
    from libs.cloudCameras.mgFiles import mgFileFind
    id = int(id)
    if id ==0:
        response = make_response(b'iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVQYV2NgYAAAAAMAAWgmWQ0AAAAASUVORK5CYII=')
        response.headers['Content-Type'] = 'image/png'
        return response
    _kbImg = mgFileFind(id)
    if not _kbImg:
        # data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVQYV2NgYAAAAAMAAWgmWQ0AAAAASUVORK5CYII=
        response = make_response(b'iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVQYV2NgYAAAAAMAAWgmWQ0AAAAASUVORK5CYII=')
        response.headers['Content-Type'] = 'image/png'
        return response
    file = _kbImg['file']
    byte_im = file.stream.getvalue()
    response = make_response(byte_im)
    if _kbImg['contentType']:
        response.headers['Content-Type'] = _kbImg['contentType']
    else:
        response.headers['Content-Type'] = 'application/octet-stream'
        response.headers["Content-Disposition"] = "attachment; filename={}"._kbImg['filename']


    return response

@app.route('/mgfile_get/<id>', methods=['GET', 'POST'])
def mgfile_get(id):
    # from libs import mgFiles
    from libs.cloudCameras.mgFiles import mgFileFind
    if id is None:
        response = make_response(b'iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVQYV2NgYAAAAAMAAWgmWQ0AAAAASUVORK5CYII=')
        response.headers['Content-Type'] = 'image/png'
        return response
    id = int(id)
    _kbImg = mgFileFind(id)
    if not _kbImg:
        # data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVQYV2NgYAAAAAMAAWgmWQ0AAAAASUVORK5CYII=
        response = make_response(b'iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVQYV2NgYAAAAAMAAWgmWQ0AAAAASUVORK5CYII=')
        response.headers['Content-Type'] = 'image/png'
        return response
    file = _kbImg['file']
    response = make_response(file.stream.getvalue())
    if _kbImg['contentType']:
        response.headers['Content-Type'] = _kbImg['contentType']
    else:
        response.headers['Content-Type'] = 'application/octet-stream'
        response.headers["Content-Disposition"] = "attachment; filename={}"._kbImg['filename']
    return response


from PIL import Image
from io import BytesIO
import imutils
import numpy as np
@app.route('/image_img256/<int:id>', methods=['GET', 'POST'])
def image_img256(id):
    from libs.cloudCameras.mgFiles import mgFileFind
    id = int(id)
    if id ==0:
        response = make_response(b'iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVQYV2NgYAAAAAMAAWgmWQ0AAAAASUVORK5CYII=')
        response.headers['Content-Type'] = 'image/png'
        return response
    _kbImg = mgFileFind(id)
    if not _kbImg:
        # data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVQYV2NgYAAAAAMAAWgmWQ0AAAAASUVORK5CYII=
        response = make_response(b'iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVQYV2NgYAAAAAMAAWgmWQ0AAAAASUVORK5CYII=')
        response.headers['Content-Type'] = 'image/png'
        return response
    file = _kbImg['file']
    byte_im = file.stream.getvalue()
    img256 = np.array(Image.open(BytesIO(byte_im))) 
    img256 = imutils.resize(img256, 256)
    byte_im256 = base64.b64encode(cv2.imencode('.png', img256)[1]).decode()
    byte_im256 = base64.b64decode(byte_im256.encode())
    response = make_response(byte_im256)
    if _kbImg['contentType']:
        response.headers['Content-Type'] = _kbImg['contentType']
    else:
        response.headers['Content-Type'] = 'application/octet-stream'
        response.headers["Content-Disposition"] = "attachment; filename={}"._kbImg['filename']
    return response


@app.route('/terms_of_service.html', methods=['GET', 'POST'])
def terms_of_service():
    return render_template("terms_of_service.html")

@app.route('/privacy_policy.html', methods=['GET', 'POST'])
def provacy_policy():
    return render_template("privacy_policy.html")



@app.route('/map_arrow/<degree>', methods=['GET', 'POST'])
def map_arrow(degree):
    # from libs import mgFiles
    from libs.functions import MapArrow
    if degree is None:
        response = make_response(b'iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVQYV2NgYAAAAAMAAWgmWQ0AAAAASUVORK5CYII=')
        response.headers['Content-Type'] = 'image/png'
        return response
    try:
        degree = float(degree)
        file = MapArrow(degree)
        response = make_response(file.stream.getvalue())
        response.headers['Content-Type'] = 'image/png'
        return response
    except Exception as e:
        response = make_response(b'iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVQYV2NgYAAAAAMAAWgmWQ0AAAAASUVORK5CYII=')
        response.headers['Content-Type'] = 'image/png'
        return response