from flask import Blueprint, render_template, flash, redirect, url_for, request, send_file, send_from_directory, session, Response, jsonify

from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_login import current_user, login_user, login_required, LoginManager, logout_user
import os
from pathlib import Path

import os, re
import json
from datetime import datetime
import time
from decimal import Decimal

from flask import render_template, jsonify, request, redirect, url_for, make_response, send_file, flash
from jinja2 import Template
from werkzeug.utils import secure_filename
from werkzeug.urls import url_parse

from config import Config

from auth.models import User
from auth.decorators import admin_required, permission_required

from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, BooleanField, SubmitField, TextAreaField, SelectField, DateTimeField, DateField, FloatField
from wtforms import widgets, SelectMultipleField
from wtforms.validators import ValidationError, DataRequired, Email, EqualTo, Length, Regexp
from flask_wtf.file import FileField, FileAllowed, FileRequired
# from wtforms import MultipleFileField
class MultiCheckboxField(SelectMultipleField):
    widget = widgets.ListWidget(prefix_label=False)
    option_widget = widgets.CheckboxInput()

def base32secret(length: int = 32, username = '', password_hash = '') -> str:
    base32secret3232 = 'PUP723LY7ALUWRLB2SVDXERJDHVEQJWX'
    from typing import Sequence
    chars: Sequence[str] = list("ABCDEFGHIJKLMNOPQRSTUVWXYZ234567")
    if length < 32:
        raise ValueError("Secrets should be at least 160 bits")
    _chars = list('{}{}{}'.format(username, password_hash,base32secret3232).upper())
    s_chars = list("".join(_char if _char in chars else '' for _char in _chars))
    return "".join(s_chars[i] for i in range(length))

def xOTP(username = '', password_hash = '', otp = None, nextOTP = False):
    import pyotp
    interval = 60*60*24
    base32secret3232 = base32secret(username=username, password_hash=password_hash)
    totp = pyotp.TOTP(base32secret3232, interval=interval)
    if nextOTP:
        resp = []
        # resp.append(totp.now())
        for i in range(7):
            _at = datetime.timestamp(datetime.now()) + i*interval
            resp.append(totp.at(_at))
            pass
        return resp
    if otp == None:
        return(totp.now())
    else:
        return totp.verify(str(otp))


from auth.config import static_folder, template_folder
auth = Blueprint('auth', __name__, template_folder='templates', static_folder='static')

@auth.route('/')
def index():
    return render_template('auth/index.html')
    resp = {
        'resp': True
    }
    return jsonify(resp)

@auth.route('/test')
def test():
    
    fontpath = os.path.join(Path(os.path.abspath(os.path.dirname(__file__))).parent, 'auth','font','OpenSans-Regular.ttf')
    url_for('auth.confirm', token='xxx')
    return render_template('test.html')
    return 'test'+static_folder

@auth.route('/about', methods=['GET', 'POST'])
def about():
    return render_template('auth/about.html')

@auth.route('/images/<path:pars>', methods=['GET', 'POST'])
def images(pars):
    from auth.config import _basedir
    params = str(pars).split('/')
    _file = os.path.join(str(_basedir),'auth','static','auth', 'images')
    for _str in params:
        _file = os.path.join(_file, _str)
    if os.path.exists(_file):
        return send_file(_file)
    else:
        _file = os.path.join(str(_basedir),'auth','static','auth', 'images','no_image.png')
        return send_file(_file)

@auth.route('/login',methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('auth.index'))
    from auth.models import User, init_account
    uc = User.query.count()
    if uc == 0:
        init_account()
    class EmptyForm(FlaskForm):
        username = StringField('Username', validators=[DataRequired()])
        password = PasswordField('Password', validators=[DataRequired()],render_kw={"autocomplete": "new-password"})
        otp = StringField('otp')
        remember_me = BooleanField('Keep me logged in')
        submit = SubmitField('Log In')
    form = EmptyForm()
    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data).first()
        if user is None or not user.check_password(form.password.data):
            flash('Invalid username or password')
            return redirect(url_for('auth.login'))
        if not user.is_active:
            flash('User is deactivated')
            return redirect(url_for('auth.login'))
        if not user.confirmed:
            flash('User not confirmed')
            return redirect(url_for('auth.login'))
        otp = str(form.otp.data)
        if xOTP(username=user.username, password_hash=user.password_hash, otp=otp):
            login_user(user, remember=form.remember_me.data)
            if current_user.is_authenticated:
                return redirect(url_for('index'))
            next_page = request.args.get('next')
            if not next_page or url_parse(next_page).netloc != '':
                next_page = url_for('auth.index')
            return redirect(next_page)
        else:
            flash('otp is incorrect')
            # return redirect(url_for('auth.login'))
    return render_template('auth/login.html', form = form)

@auth.route('/avatars/<path:filename>')
def get_avatar(filename):
    from auth import app
    return send_from_directory(app.config['AVATARS_SAVE_PATH'], filename)

@auth.route('/logout')
def logout():
    logout_user()
    return redirect(url_for('auth.index'))
    # return render_template('auth/logout.html')

@auth.route('/register', methods=['GET', 'POST'])
def register():
    from app import app, db
    from auth.models import Department
    from auth import mail
    from flask_mail import Message
    from auth import authConfig
    from PIL import Image
    from auth import avatars
    from hashlib import md5
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    class EmptyForm(FlaskForm):
        username = StringField('Username', validators=[DataRequired(),Length(1, 64), Regexp('^[A-Za-z][A-Za-z0-9_.]*$', 0,
        'Usernames must have only letters, numbers, dots or underscores')])
        email = StringField('Email', validators=[DataRequired(), Length(1, 64), Email()])
        password = PasswordField('Password', validators=[DataRequired(), Length(min=4, max=20)])
        password2 = PasswordField(
            'Repeat Password', validators=[DataRequired(), EqualTo('password',message='Passwords must match.')])
        department_id = SelectField('Department', choices=[], coerce=int)
        image = FileField('Image for avatar', validators=[
            FileAllowed(['jpg', 'png'], 'The file format should be .jpg or .png.')
        ])

        submit = SubmitField('Register')

        def validate_username(self, username):
            user = User.query.filter_by(username=username.data).first()
            if user is not None:
                raise ValidationError('Please use a different username.')

        def validate_email(self, email):
            user = User.query.filter_by(email=email.data).first()
            if user is not None:
                raise ValidationError('Please use a different email address.')

    form = EmptyForm()
    departments = db.session.query(Department).order_by(Department.id.asc()).all()
    form.department_id.choices = [(g.id, g.name) for g in departments]
    if form.validate_on_submit():
        user = User(username=str(form.username.data).strip().lower(), email=str(form.email.data).strip().lower())
        user.set_password(form.password.data)
        user.department_id = form.department_id.data
        db.session.add(user)
        db.session.commit()
        if 'image' in request.files:
            file = request.files['image']
            if file.filename == '':
                flash('No selected file')
                import pyavagen
                avatar = pyavagen.Avatar(pyavagen.CHAR_AVATAR, size=500, string=user.username)
                filename = 'avatar.png'
                avatar.generate().save(os.path.join(app.config['UPLOAD_FOLDER'], filename))

                raw_img = Image.open(os.path.join(app.config['UPLOAD_FOLDER'], filename))
                sizes = app.config['AVATARS_SIZE_TUPLE']
                avatar_s = avatars.resize_avatar(raw_img, base_width=sizes[0])
                avatar_m = avatars.resize_avatar(raw_img, base_width=sizes[1])
                avatar_l = avatars.resize_avatar(raw_img, base_width=sizes[2])

                digest = md5(user.email.lower().encode('utf-8')).hexdigest()

                filename_s = digest + '_s.png'
                filename_m = digest + '_m.png'
                filename_l = digest + '_l.png'

                path_s = os.path.join(app.config['AVATARS_SAVE_PATH'], filename_s)
                path_m = os.path.join(app.config['AVATARS_SAVE_PATH'], filename_m)
                path_l = os.path.join(app.config['AVATARS_SAVE_PATH'], filename_l)

                avatar_s.save(path_s, optimize=True, quality=85)
                avatar_m.save(path_m, optimize=True, quality=85)
                avatar_l.save(path_l, optimize=True, quality=85)

            elif file:
                filename = secure_filename(file.filename)
                file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
                # try:
                raw_img = Image.open(os.path.join(app.config['UPLOAD_FOLDER'], filename))
                sizes = app.config['AVATARS_SIZE_TUPLE']
                avatar_s = avatars.resize_avatar(raw_img, base_width=sizes[0])
                avatar_m = avatars.resize_avatar(raw_img, base_width=sizes[1])
                avatar_l = avatars.resize_avatar(raw_img, base_width=sizes[2])

                digest = md5(user.email.lower().encode('utf-8')).hexdigest()

                filename_s = digest + '_s.png'
                filename_m = digest + '_m.png'
                filename_l = digest + '_l.png'

                path_s = os.path.join(app.config['AVATARS_SAVE_PATH'], filename_s)
                path_m = os.path.join(app.config['AVATARS_SAVE_PATH'], filename_m)
                path_l = os.path.join(app.config['AVATARS_SAVE_PATH'], filename_l)

                avatar_s.save(path_s, optimize=True, quality=85)
                avatar_m.save(path_m, optimize=True, quality=85)
                avatar_l.save(path_l, optimize=True, quality=85)
        token = user.generate_confirmation_token()
        text_body = render_template('auth/email/confirm.txt', user=user, token=token)
        html_body = render_template('auth/email/confirm.html', user=user, token=token)
        try:
            from auth.email import send_email
            send_email(subject='Confirmation email', sender=app.config['ADMINS'][0],  recipients = [user.email], text_body=text_body, html_body=html_body)
            flash('A new confirmation email has been sent to you by email (to {}).'.format(user.email))
        except:
            flash('Email can not send (to {}). Please ask adminstrator to active your account'.format(user.email))
            pass

        
        return redirect(url_for('auth.login'))
    return render_template('auth/blank.html', title='Register', form=form, type = 'Register')

@auth.route('/confirm/<token>')
@login_required
def confirm(token):
    from auth import db
    if current_user.confirmed:
        return redirect(url_for('auth.index'))
    if current_user.confirm(token):
        db.session.commit()
        flash('You have confirmed your account. Thanks!')
    else:
        flash('The confirmation link is invalid or has expired.')
    return redirect(url_for('auth.index'))

@auth.route('/reset_password_request', methods=['GET', 'POST'])
def reset_password_request():
    from auth.email import send_password_reset_email
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    class EmptyForm(FlaskForm):
        email = StringField('Email', validators=[DataRequired(), Email()])
        submit = SubmitField('Request Password Reset')
    form = EmptyForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data).first()
        if user:
            # send_password_reset_email(user)
            try:
                send_password_reset_email(user)
                flash('Check your email for the instructions to reset your password')
            except:
                flash('Error: Can not send email')   
        if not user:
            flash('Not User')
        return redirect(url_for('auth.login'))
    return render_template('auth/blank.html',
                           title='Reset Password', form=form)
@auth.route('/reset_password/<token>', methods=['GET', 'POST'])
def reset_password(token):
    from auth import db
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    user = User.verify_reset_password_token(token)
    if not user:
        return redirect(url_for('auth.index'))
    class EmptyForm(FlaskForm):
        password = PasswordField('Password', validators=[DataRequired()])
        password2 = PasswordField('Repeat Password', validators=[DataRequired(), EqualTo('password')])
        submit = SubmitField('Request Password Reset') 
    form = EmptyForm()
    if form.validate_on_submit():
        user.set_password(form.password.data)
        user.confirmed = True
        db.session.commit()
        flash('Your password has been reset.')
        return redirect(url_for('auth.login'))
    return render_template('auth/blank.html', form=form)

# Member & member

@auth.route('/members', methods=['GET', 'POST'])
@login_required
def members():
    from auth import app, db
    from flask_paginate import Pagination, get_page_args
    page = request.args.get('page', 1, type=int)
    per_page = app.config['ITEMS_PER_PAGE']
    users = db.session.query(User).filter(User.confirmed == True).order_by(User.id.asc()).paginate(page, app.config[
        'ITEMS_PER_PAGE'], False)
    total = users.total
    pagination = Pagination(page=page, per_page=per_page, total=total, css_framework='bootstrap4')
    return render_template("auth/members.html", title='Home Page',users=users.items, pagination=pagination)

@auth.route('/member/<user_id>', methods=['GET', 'POST'])
@login_required
@admin_required
def member(user_id):
    from auth import app, db
    from auth.models import Role, Department
    from PIL import Image
    from auth import avatars
    from hashlib import md5
    user_id = int(user_id)
    edituser = User.query.filter_by(id=user_id).first()
    class EmptyForm(FlaskForm):
        image = FileField('Image for avatar', validators=[
        FileAllowed(['jpg', 'png'], 'The file format should be .jpg or .png.')
        ])
        fullname = StringField('Full name', validators=[Length(min=0, max=140)])
        emp_code = StringField('Emp code', validators=[Length(min=0, max=20)])
        department_id = SelectField('Department', choices=[], coerce=int)
        role_id = SelectField('Role', choices=[], coerce=int)
        password = PasswordField('Password', validators=[])
        password2 = PasswordField(
            'Repeat Password', validators=[EqualTo('password',message='Passwords must match.')])
        active = BooleanField('active')
        confirmed = BooleanField('confirmed')
        
        about_me = TextAreaField('About me', validators=[Length(min=0, max=140)])
        submit = SubmitField('Submit')
        def __init__(self, departments, *args, **kwargs):
            super(EmptyForm, self).__init__(*args, **kwargs)
            self.departments = departments
    form = EmptyForm(user_id)
    roles = db.session.query(Role).order_by(Role.id.asc()).all()
    form.role_id.choices = [(g.id, g.name) for g in roles]
    departments = db.session.query(Department).order_by(Department.id.asc()).all()
    form.department_id.choices = [(g.id, g.name) for g in departments]
    if request.method == 'POST':
        if not form.validate_on_submit():
            flash('Failed validation')
    if form.validate_on_submit():
        if user_id == current_user.id or current_user.is_administrator():
            edituser.department_id = form.department_id.data
            edituser.fullname = form.fullname.data
            edituser.emp_code = form.emp_code.data if form.emp_code.data else None
            if current_user.is_administrator():
                edituser.role_id = form.role_id.data
            edituser.about_me = form.about_me.data
            if edituser.is_administrator():
                if form.active.data ==False or form.confirmed.data ==False:
                    flash('You can not deactivate administrator user')
                    edituser.active = True
                    edituser.confirmed = True
            else:
                edituser.active = form.active.data
                edituser.confirmed = form.confirmed.data
            db.session.commit()
            if form.password.data:
                str_pw = form.password.data
                if len(str_pw)>=8:
                    edituser.set_password(str_pw)
                    db.session.commit()
                    flash('password update')
            if 'image' in request.files:
                file = request.files['image']
                if file.filename == '':
                    pass
                elif file:
                    filename = secure_filename(file.filename)
                    file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
                    # try:
                    raw_img = Image.open(os.path.join(app.config['UPLOAD_FOLDER'], filename))
                    sizes = app.config['AVATARS_SIZE_TUPLE']
                    avatar_s = avatars.resize_avatar(raw_img, base_width=sizes[0])
                    avatar_m = avatars.resize_avatar(raw_img, base_width=sizes[1])
                    avatar_l = avatars.resize_avatar(raw_img, base_width=sizes[2])

                    digest = md5(edituser.email.lower().encode('utf-8')).hexdigest()

                    filename_s = digest + '_s.png'
                    filename_m = digest + '_m.png'
                    filename_l = digest + '_l.png'

                    path_s = os.path.join(app.config['AVATARS_SAVE_PATH'], filename_s)
                    path_m = os.path.join(app.config['AVATARS_SAVE_PATH'], filename_m)
                    path_l = os.path.join(app.config['AVATARS_SAVE_PATH'], filename_l)

                    avatar_s.save(path_s, optimize=True, quality=85)
                    avatar_m.save(path_m, optimize=True, quality=85)
                    avatar_l.save(path_l, optimize=True, quality=85)

            flash('Success!')
        else:
            pass
        # return redirect(url_for('members'))
    form.fullname.data = edituser.fullname
    form.emp_code.data = edituser.emp_code
    form.about_me.data = edituser.about_me
    form.department_id.data = edituser.department_id
    form.role_id.data = edituser.role_id
    form.active.data = edituser.active
    form.confirmed.data = edituser.confirmed

    # edituser = User.query.filter_by(id=user_id).first()
    # form.department_id.default = edituser.department_id
    return render_template("auth/member.html", title=edituser.username, form=form, edituser=edituser)

@auth.route('/add-member', methods=['GET', 'POST'])
@admin_required
def add_member():
    from auth import app, db
    from auth.models import Role, Department
    from PIL import Image
    from auth import avatars
    from hashlib import md5
    class RegistrationForm(FlaskForm):
        username = StringField('Username', validators=[DataRequired(),Length(1, 64), Regexp('^[A-Za-z][A-Za-z0-9_.]*$', 0,
            'Usernames must have only letters, numbers, dots or underscores')])
        email = StringField('Email', validators=[DataRequired(), Length(1, 64), Email()])
        password = PasswordField('Password', validators=[DataRequired(), Length(min=4, max=20)])
        password2 = PasswordField(
            'Repeat Password', validators=[DataRequired(), EqualTo('password',message='Passwords must match.')])
        department_id = SelectField('Department', choices=[], coerce=int)
        image = FileField('Image for avatar', validators=[
            FileAllowed(['jpg', 'png'], 'The file format should be .jpg or .png.')
        ])

        submit = SubmitField('Register')

        def validate_username(self, username):
            user = User.query.filter_by(username=username.data).first()
            if user is not None:
                raise ValidationError('Please use a different username.')

        def validate_email(self, email):
            user = User.query.filter_by(email=email.data).first()
            if user is not None:
                raise ValidationError('Please use a different email address.')

    form = RegistrationForm()
    departments = db.session.query(Department).order_by(Department.id.asc()).all()
    form.department_id.choices = [(g.id, g.name) for g in departments]
    if form.validate_on_submit():
        user = User(username=str(form.username.data).strip().lower(), email=str(form.email.data).strip().lower())
        user.set_password(form.password.data)
        user.department_id = form.department_id.data
        user.confirmed = True
        db.session.add(user)
        db.session.commit()
        if 'image' in request.files:
            file = request.files['image']
            if file.filename == '':
                flash('No selected file')
                import pyavagen
                avatar = pyavagen.Avatar(pyavagen.CHAR_AVATAR, size=500, string=user.username)
                filename = 'avatar.png'
                avatar.generate().save(os.path.join(app.config['UPLOAD_FOLDER'], filename))

                raw_img = Image.open(os.path.join(app.config['UPLOAD_FOLDER'], filename))
                sizes = app.config['AVATARS_SIZE_TUPLE']
                avatar_s = avatars.resize_avatar(raw_img, base_width=sizes[0])
                avatar_m = avatars.resize_avatar(raw_img, base_width=sizes[1])
                avatar_l = avatars.resize_avatar(raw_img, base_width=sizes[2])

                digest = md5(user.email.lower().encode('utf-8')).hexdigest()

                filename_s = digest + '_s.png'
                filename_m = digest + '_m.png'
                filename_l = digest + '_l.png'

                path_s = os.path.join(app.config['AVATARS_SAVE_PATH'], filename_s)
                path_m = os.path.join(app.config['AVATARS_SAVE_PATH'], filename_m)
                path_l = os.path.join(app.config['AVATARS_SAVE_PATH'], filename_l)

                avatar_s.save(path_s, optimize=True, quality=85)
                avatar_m.save(path_m, optimize=True, quality=85)
                avatar_l.save(path_l, optimize=True, quality=85)
            elif file:
                filename = secure_filename(file.filename)
                file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
                # try:
                raw_img = Image.open(os.path.join(app.config['UPLOAD_FOLDER'], filename))
                sizes = app.config['AVATARS_SIZE_TUPLE']
                avatar_s = avatars.resize_avatar(raw_img, base_width=sizes[0])
                avatar_m = avatars.resize_avatar(raw_img, base_width=sizes[1])
                avatar_l = avatars.resize_avatar(raw_img, base_width=sizes[2])

                digest = md5(user.email.lower().encode('utf-8')).hexdigest()

                filename_s = digest + '_s.png'
                filename_m = digest + '_m.png'
                filename_l = digest + '_l.png'

                path_s = os.path.join(app.config['AVATARS_SAVE_PATH'], filename_s)
                path_m = os.path.join(app.config['AVATARS_SAVE_PATH'], filename_m)
                path_l = os.path.join(app.config['AVATARS_SAVE_PATH'], filename_l)

                avatar_s.save(path_s, optimize=True, quality=85)
                avatar_m.save(path_m, optimize=True, quality=85)
                avatar_l.save(path_l, optimize=True, quality=85)
        token = user.generate_confirmation_token()
        text_body = render_template('auth/email/confirm.txt', user=user, token=token)
        html_body = render_template('auth/email/confirm.html', user=user, token=token)
        try:
            from auth.email import send_email
            send_email(subject='Confirmation email', sender=app.config['ADMINS'][0],  recipients = [user.email], text_body=text_body, html_body=html_body)
            flash('A new notification email has been sent to new member by email (to {}).'.format(user.email))
        except:
            flash('Email can not sent to new member by email (to {}).'.format(user.email))
            pass   # avatars.save_avatar(filename)
        return redirect(url_for('auth.members'))
    # return render_template('register.html', title='Register', form=form)
    return render_template('auth/add_member.html', form=form)

@auth.route('/user/<username>')
@login_required
def user(username):
    from auth import app, db
    from flask_paginate import Pagination, get_page_args
    from auth.models import Post
    user = User.query.filter_by(username=username).first_or_404()
    # posts = user.posts.order_by(Post.timestamp.desc()).all()

    page = request.args.get('page', 1, type=int)
    per_page = app.config['ITEMS_PER_PAGE']

    posts = user.posts.order_by(Post.timestamp.desc()).paginate(page, app.config['ITEMS_PER_PAGE'], False)
    # total = Post.query.count()
    total = posts.total
    pagination = Pagination(page=page, per_page=per_page, total=total, css_framework='bootstrap4')
    return render_template("auth/user.html", title='Home Page', user=user, posts=posts.items, pagination=pagination)

@auth.route('/change_password', methods=['GET', 'POST'])
def change_password():
    from auth import app, db
    class EmptyForm(FlaskForm):
        current_password = PasswordField('Current Password', validators=[DataRequired()])
        new_password = PasswordField('New Password', validators=[DataRequired()])
        confirm_password = PasswordField('Confirm Password', validators=[DataRequired()])
        submit = SubmitField('Change Password')
    form = EmptyForm()
    # if current_user.is_authenticated:
    #     return render_template('reset_password_request.html',
    #                            title='Reset Password', form=form)
    if form.validate_on_submit():
        current_password = form.current_password.data
        new_password = form.new_password.data
        confirm_password = form.confirm_password.data
        notification = ''
        if current_user.check_password(current_password):
            if new_password == confirm_password:
                current_user.set_password(new_password)
                db.session.commit()
                notification = 'Success. Please login again username {} by new password'.format(current_user.username)
                flash(notification)
                return redirect(url_for('auth.logout'))
            else:
                notification = 'Confirm Password is wrong!'
        else:
            notification = 'Current Password is not valid!'
        return render_template('auth/blank.html', title='Change Password', form=form, notification=notification)
    return render_template('auth/blank.html', title='Change Password', form=form)

@auth.route('/edit_profile', methods=['GET', 'POST'])
@login_required
def edit_profile():
    from auth import app, db
    from auth.models import Role, Department
    from PIL import Image
    from auth import avatars
    from hashlib import md5
    user_id = current_user.id
    user_id = int(user_id)
    edituser = User.query.filter_by(id=user_id).first()
    class EmptyForm(FlaskForm):
        image = FileField('Image for avatar', validators=[
        FileAllowed(['jpg', 'png'], 'The file format should be .jpg or .png.')
        ])
        fullname = StringField('Full name', validators=[Length(min=0, max=140)])
        about_me = TextAreaField('About me', validators=[Length(min=0, max=140)])
        submit = SubmitField('Submit')
        def __init__(self, departments, *args, **kwargs):
            super(EmptyForm, self).__init__(*args, **kwargs)
            self.departments = departments
    form = EmptyForm(user_id)
    if request.method == 'POST':
        if not form.validate_on_submit():
            flash('Failed validation')
    if form.validate_on_submit():
        if user_id == current_user.id or current_user.is_administrator():
            edituser.fullname = form.fullname.data
            edituser.about_me = form.about_me.data
            db.session.commit()
            if 'image' in request.files:
                file = request.files['image']
                if file.filename == '':
                    pass
                elif file:
                    filename = secure_filename(file.filename)
                    file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
                    # try:
                    raw_img = Image.open(os.path.join(app.config['UPLOAD_FOLDER'], filename))
                    sizes = app.config['AVATARS_SIZE_TUPLE']
                    avatar_s = avatars.resize_avatar(raw_img, base_width=sizes[0])
                    avatar_m = avatars.resize_avatar(raw_img, base_width=sizes[1])
                    avatar_l = avatars.resize_avatar(raw_img, base_width=sizes[2])

                    digest = md5(edituser.email.lower().encode('utf-8')).hexdigest()

                    filename_s = digest + '_s.png'
                    filename_m = digest + '_m.png'
                    filename_l = digest + '_l.png'

                    path_s = os.path.join(app.config['AVATARS_SAVE_PATH'], filename_s)
                    path_m = os.path.join(app.config['AVATARS_SAVE_PATH'], filename_m)
                    path_l = os.path.join(app.config['AVATARS_SAVE_PATH'], filename_l)

                    avatar_s.save(path_s, optimize=True, quality=85)
                    avatar_m.save(path_m, optimize=True, quality=85)
                    avatar_l.save(path_l, optimize=True, quality=85)

            flash('Success!')
        else:
            pass
        # return redirect(url_for('members'))
    form.fullname.data = edituser.fullname
    form.about_me.data = edituser.about_me

    # edituser = User.query.filter_by(id=user_id).first()
    # form.department_id.default = edituser.department_id
    return render_template("auth/member.html", title=edituser.username, form=form, edituser=edituser)

@auth.route('/departments', methods=['GET', 'POST'])
@login_required
def departments():
    from auth import app, db
    from flask_paginate import Pagination, get_page_args
    from auth.models import Department

    page = request.args.get('page', 1, type=int)
    per_page = app.config['ITEMS_PER_PAGE']
    departments = db.session.query(Department).order_by(Department.id.asc()).paginate(page, app.config[
        'ITEMS_PER_PAGE'], False)
    total = departments.total
    pagination = Pagination(page=page, per_page=per_page, total=total, css_framework='bootstrap4')
    return render_template("auth/departments.html", title='Home Page', departments=departments.items, pagination=pagination)


@auth.route('/department/<department_id>', methods=['GET', 'POST'])
@login_required
def department(department_id):
    from auth import app, db
    from auth.models import Department
    department_id = int(department_id)
    dept = Department.query.filter_by(id=department_id).first()
    class EmptyForm(FlaskForm):
        name = StringField('Name', validators=[Length(min=0, max=140)])
        submit = SubmitField('Submit')
    form = EmptyForm()
    if form.validate_on_submit():
        if department_id == 0:
            newdept = Department(name=form.name.data)
            db.session.add(newdept)
            db.session.commit()
            return redirect(url_for('auth.department', department_id=newdept.id))
        else:
            dept.name = form.name.data
            db.session.commit()
            return redirect(url_for('auth.departments'))

    dept_name = ''
    if department_id != 0:
        form.name.data = dept.name
        dept_name = dept.name
    return render_template("auth/department.html", title=dept_name, form=form, dept=dept)

@auth.route('/send_message/<recipient>', methods=['GET', 'POST'])
@login_required
def send_message(recipient):
    from auth import app, db
    from auth.models import Message, User
    from sqlalchemy import or_, and_
    from flask_paginate import Pagination, get_page_args

    user = User.query.filter_by(username=recipient).first_or_404()
    class EmptyForm(FlaskForm):
        message = StringField('', validators=[DataRequired(), Length(min=0, max=140)])
        submit = SubmitField('Submit')
    form = EmptyForm()
    if form.validate_on_submit():
        msg = Message(author=current_user, recipient=user, body=form.message.data)
        db.session.add(msg)
        db.session.commit()
        user.add_notification('unread_message_count', user.new_messages())
        db.session.commit()
        flash('Your message has been sent.')
        # return redirect(url_for('user', username=recipient))
    form.message.data = ''
    page = request.args.get('page', 1, type=int)
    per_page = app.config['ITEMS_PER_PAGE']
    messages = db.session.query(Message).filter(
        or_(and_(Message.sender_id == current_user.id, Message.recipient_id == user.id),
            and_(Message.sender_id == user.id, Message.recipient_id == current_user.id))).order_by(
        Message.timestamp.desc()).paginate(page, app.config['ITEMS_PER_PAGE'], False)
    total = messages.total
    pagination = Pagination(page=page, per_page=per_page, total=total, css_framework='bootstrap4')

    return render_template('auth/send_message.html', title='Send Message',
                           form=form, recipient=recipient, messages=messages.items, pagination=pagination)

@auth.route('/messages')
@login_required
def messages():
    from auth import app, db
    from auth.models import Message, User, Department
    from sqlalchemy import or_, and_
    from flask_paginate import Pagination, get_page_args

    departments = Department.query.all()
    current_user.last_message_read_time = datetime.utcnow()
    current_user.add_notification('unread_message_count', 0)
    db.session.commit()
    db.session.commit()
    page = request.args.get('page', 1, type=int)
    per_page = app.config['ITEMS_PER_PAGE']
    messages = db.session.query(Message).filter(
        or_(Message.sender_id == current_user.id, Message.recipient_id == current_user.id)).order_by(
        Message.timestamp.desc()).paginate(page, app.config['ITEMS_PER_PAGE'], False)
    total = messages.total
    pagination = Pagination(page=page, per_page=per_page, total=total, css_framework='bootstrap4')
    return render_template("auth/messages.html", title='Home Page',
                           messages=messages.items, pagination=pagination, departments = departments)

# Roles and Permission
@auth.route('/roles', methods=['GET', 'POST'])
@login_required
@admin_required
def roles():
    from auth import app, db
    from auth.models import Role, Permission
    roles = db.session.query(Role).order_by(Role.id.asc()).all()
    items = {}
    for role in roles:
        pass
    class EmptyForm(FlaskForm):
        pass
    form = EmptyForm()
    return render_template("auth/roles.html", title='Home Page', type='Roles',roles=roles, Permission = Permission)

# System Parameters
@auth.route('/parameter/<int:id>', methods=['GET', 'POST'])
@login_required
def parameter(id):
    from auth import app, db
    from auth.models import Parameters
    class xEmpty(Parameters):
        pass
    i_id = int(id)

    class EmptyForm(FlaskForm):
        if i_id ==0:
            name = StringField('name', validators=[Length(min=2, max=140)])
        else:
            name = StringField('name', render_kw={'readonly': True})
        value = StringField('value', validators=[Length(min=1, max=140)])
        submit = SubmitField('Submit')
    form = EmptyForm()
    reg_str = "^[A-Za-z0-9_-]*$"
    if int(i_id) == 0:
        if form.validate_on_submit():
            import re
            input_str = str(form.name.data)
            if bool(re.match(reg_str, input_str)):
                try:
                    o_new = xEmpty()
                    form.populate_obj(o_new)
                    db.session.add(o_new)
                    db.session.commit()
                    id = o_new.id
                    return redirect(url_for('auth.parameter', id=id))
                except Exception as e:
                    db.session.rollback()
                    t_msg = ''
                    if hasattr(e, 'message'):
                        t_msg = e.message
                    else:
                        t_msg = str(e)
                    flash(t_msg)
                return redirect(url_for('auth.parameter', id=id))
            else:
                t_msg = 'Key of value must be match with {}'.format(reg_str)
                flash(t_msg)
        return render_template('auth/auth_parameter.html', form=form, back_url = url_for('auth.parameters'), caption = 'System Parameters')
    if int(i_id) != 0:
        o_current = xEmpty.query.filter_by(id=id).first()
        if form.validate_on_submit():
            import re
            input_str = str(form.name.data)
            if bool(re.match(reg_str, input_str)):
                try:
                    form.populate_obj(o_current)
                    db.session.commit()
                    t_msg = 'Success' 
                    flash(t_msg)
                except Exception as e:
                    db.session.rollback()
                    t_msg = ''
                    if hasattr(e, 'message'):
                        t_msg = e.message
                    else:
                        t_msg = str(e)
                    flash(t_msg)
            else:
                t_msg = 'Key of value must be match with {}'.format(reg_str)
                flash(t_msg)
        else:
            if request.method == 'POST':
                t_msg = form.errors 
                flash(t_msg, 'danger')
                o_current = xEmpty.query.filter_by(id=id).first()
                pass
        form = EmptyForm(obj=o_current)
    return render_template('auth/auth_parameter.html', form=form, back_url = url_for('auth.parameters'), caption = 'System Parameyers ' + str(id), )

@auth.route('/parameters', methods=['GET', 'POST'])
@login_required
def parameters():
    from auth import app, db
    from flask_paginate import Pagination, get_page_args
    from auth.models import Parameters
    class xEmpty(Parameters):
        pass
    page = request.args.get('page', 1, type=int)
    per_page = app.config['ITEMS_PER_PAGE']
    o_items = xEmpty.query.order_by(xEmpty.id.asc()).paginate(page,per_page, False)
    total = o_items.total
    pagination = Pagination(page=page, per_page=per_page, total=total, css_framework='bootstrap4')
    return render_template('auth/auth_parameters.html', o_items = o_items.items, caption = 'System Parameters', pagination = pagination, edit_url = 'auth.parameter')


@auth.route('/otp',methods=['GET', 'POST'])
def otp():
    # import pyotp
    nextotp = None
    class EmptyForm(FlaskForm):
        username = StringField('Username', validators=[DataRequired()])
        otp = StringField('otp')
        submit = SubmitField('Generate')
    form = EmptyForm()
    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data).first()
        if user is None:
            flash('Invalid username')
            return redirect(url_for('auth.otp'))
        if not user.is_active:
            flash('User is deactivated')
            return redirect(url_for('auth.otp'))
        if not user.confirmed:
            flash('User not confirmed')
            return redirect(url_for('auth.otp'))
        if user:

            try:
                username = user.username
                password_hash = user.password_hash
                if form.otp.data:
                    otp = form.otp.data
                    if xOTP(username=username, password_hash=password_hash, otp=otp):
                        flash('otp is correct')
                    else:
                        flash('otp is incorrect')

                form.otp.data = str(xOTP(username=username, password_hash=password_hash))
                nextotp = xOTP(username=username, password_hash=password_hash, nextOTP=True)
            except Exception as e:
                t_msg = ''
                if hasattr(e, 'message'):
                    t_msg = e.message
                else:
                    t_msg = str(e)
                flash(t_msg)
    else:
        if request.method == 'POST':
            form.validate_on_submit()
            err_fields = {}
            for fieldName, errorMessages in form.errors.items():
                err_fields[fieldName] = errorMessages
            if len(err_fields)>0:
                t_msg = str(err_fields)
                flash(t_msg)   
    return render_template('auth/otp.html', form = form, nextotp = nextotp)

# -------------------------------------------------------------------------------
# Temlate for update and list one table
# -------------------------------------------------------------------------------
@auth.route('/empty/<int:id>', methods=['GET', 'POST'])
@login_required
def empty(id):
    # i = []
    # print(i['x'])
    from auth import app, db
    from auth.models import AuthEmpty
    class xEmpty(AuthEmpty):
        pass
    class EmptyForm(FlaskForm):
        field1 = StringField('field1', validators=[Length(min=2, max=140)])
        field2 = StringField('field2', validators=[Length(min=2, max=140)])
        submit = SubmitField('Submit')
    i_id = int(id)
    form = EmptyForm()
    if int(i_id) == 0:
        if form.validate_on_submit():
            try:
                o_new = xEmpty()
                form.populate_obj(o_new)
                db.session.add(o_new)
                db.session.commit()
                id = o_new.id
                return redirect(url_for('auth.empty', id=id))
            except Exception as e:
                db.session.rollback()
                t_msg = ''
                if hasattr(e, 'message'):
                    t_msg = e.message
                else:
                    t_msg = str(e)
                flash(t_msg)
            return redirect(url_for('auth.empty', id=id))
        return render_template('auth/auth_empty.html', form=form, back_url = url_for('auth.emptys'), caption = 'Authentification Empty')
    if int(i_id) != 0:
        o_current = xEmpty.query.filter_by(id=id).first()
        if form.validate_on_submit():
            try:
                form.populate_obj(o_current)
                db.session.commit()
                t_msg = 'Success' 
                flash(t_msg)
            except Exception as e:
                db.session.rollback()
                t_msg = ''
                if hasattr(e, 'message'):
                    t_msg = e.message
                else:
                    t_msg = str(e)
                flash(t_msg)
        else:
            if request.method == 'POST':
                t_msg = form.errors 
                flash(t_msg, 'danger')
                o_current = xEmpty.query.filter_by(id=id).first()
                pass
        form = EmptyForm(obj=o_current)
    return render_template('auth/auth_empty.html', form=form, back_url = url_for('auth.emptys'), caption = 'Authentification Empty ' + str(id), )

@auth.route('/emptys', methods=['GET', 'POST'])
@login_required
def emptys():
    from auth import app, db
    from flask_paginate import Pagination, get_page_args
    from auth.models import AuthEmpty
    class xEmpty(AuthEmpty):
        pass
    page = request.args.get('page', 1, type=int)
    per_page = app.config['ITEMS_PER_PAGE']
    o_items = xEmpty.query.order_by(xEmpty.id.asc()).paginate(page,per_page, False)
    total = o_items.total
    pagination = Pagination(page=page, per_page=per_page, total=total, css_framework='bootstrap4')
    return render_template('auth/auth_emptys.html', o_items = o_items.items, caption = 'Emptys List', pagination = pagination, edit_url = 'auth.empty')


# Error hander

@auth.app_errorhandler(404)
def page_not_found(e):
    return render_template('auth/404.html'), 404
    
@auth.app_errorhandler(500)
def internal_server_error(e):
    return render_template('auth/500.html'), 500

@auth.errorhandler(Exception)
def handle_exception(e):
    # pass through HTTP errors
    # from werkzeug.exceptions import HTTPException
    # if isinstance(e, HTTPException):
    #     return e
    # now you're handling non-HTTP exceptions only
    return render_template("auth/500.html", e=e), 500

