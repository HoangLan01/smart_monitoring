from decimal import Decimal
# from itsdangerous import URLSafeTimedSerializer as Serializer
from itsdangerous import TimedJSONWebSignatureSerializer as Serializer
from app import app, db
from datetime import datetime
from time import time
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import UserMixin, AnonymousUserMixin
from hashlib import md5
import jwt
import os
from flask_avatars import Identicon
from flask import url_for

import json

class User(UserMixin,db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True, index=True)
    username = db.Column(db.String(64), index=True, unique=True)
    email = db.Column(db.String(120), index=True, unique=True)
    fullname = db.Column(db.String(140))
    emp_code = db.Column(db.String(140), index=True, unique=True)
    password_hash = db.Column(db.String(128))
    role_id = db.Column(db.Integer, db.ForeignKey('roles.id'))
    department_id = db.Column(db.Integer, db.ForeignKey('departments.id'))
    confirmed = db.Column(db.Boolean, default=False)
    active = db.Column(db.Boolean, default=True)
    about_me = db.Column(db.String(140))
    last_seen = db.Column(db.DateTime, default=datetime.utcnow)
    posts = db.relationship('Post', backref='author', lazy='dynamic')


    def __repr__(self):
        return '<User {}>'.format(self.username)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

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
  
    def avatar(self, size):
        digest = md5(self.email.lower().encode('utf-8')).hexdigest()
        size = int(size)
        filename = digest
        if not os.path.exists(os.path.join(app.config['AVATARS_SAVE_PATH'], filename + '_s.png')):
            self.generate_avatar()
            pass
        if size<80:
            filename = filename + '_m.png'
        elif size<40:
            filename = filename + '_s.png'
        else:
            filename = filename + '_l.png'
        if not os.path.exists(os.path.join(app.config['AVATARS_SAVE_PATH'], filename)):
            avatar = Identicon()
            avatar.generate(text=digest)
        return url_for('auth.get_avatar', filename=filename)

    def generate_avatar(self):
        import pyavagen
        import tempfile
        from PIL import Image
        from auth import avatars
        avatar = pyavagen.Avatar(pyavagen.CHAR_AVATAR, size=500, string=self.username)
        fd, filename = tempfile.mkstemp()
        os.close(fd)
        tmp_fiename = filename+'.png'
        filename = 'avatar.png'
        avatar.generate().save(tmp_fiename)
        raw_img = Image.open(tmp_fiename)
        sizes = app.config['AVATARS_SIZE_TUPLE']
        avatar_s = avatars.resize_avatar(raw_img, base_width=sizes[0])
        avatar_m = avatars.resize_avatar(raw_img, base_width=sizes[1])
        avatar_l = avatars.resize_avatar(raw_img, base_width=sizes[2])
        digest = md5(self.email.lower().encode('utf-8')).hexdigest()
        filename_s = digest + '_s.png'
        filename_m = digest + '_m.png'
        filename_l = digest + '_l.png'
        path_s = os.path.join(app.config['AVATARS_SAVE_PATH'], filename_s)
        path_m = os.path.join(app.config['AVATARS_SAVE_PATH'], filename_m)
        path_l = os.path.join(app.config['AVATARS_SAVE_PATH'], filename_l)
        avatar_s.save(path_s, optimize=True, quality=85)
        avatar_m.save(path_m, optimize=True, quality=85)
        avatar_l.save(path_l, optimize=True, quality=85)
        os.unlink(tmp_fiename)

        pass
    def check_avatar(self, size):
        digest = md5(self.email.lower().encode('utf-8')).hexdigest()
        size = int(size)
        filename = digest
        if size<80:
            filename = filename + '_m.png'
        elif size<40:
            filename = filename + '_s.png'
        else:
            filename = filename + '_l.png'
        if not os.path.exists(os.path.join(app.config['AVATARS_SAVE_PATH'], filename)):
            avatar = Identicon()
            avatar.generate(text=digest)
        return True

    def get_reset_password_token(self, expires_in=600):
        return jwt.encode(
            {'reset_password': self.id, 'exp': time() + expires_in},
            app.config['SECRET_KEY'], algorithm='HS256')

    @staticmethod
    def verify_reset_password_token(token):
        try:
            id = jwt.decode(token, app.config['SECRET_KEY'],
                            algorithms=['HS256'])['reset_password']
        except:
            return
        return User.query.get(id)

    messages_sent = db.relationship('Message',
                                    foreign_keys='Message.sender_id',
                                    backref='author', lazy='dynamic')
    messages_received = db.relationship('Message',
                                        foreign_keys='Message.recipient_id',
                                        backref='recipient', lazy='dynamic')
    
    last_message_read_time = db.Column(db.DateTime)
    notifications = db.relationship('Notification', backref='user', lazy='dynamic')

    def new_messages(self):
        last_read_time = self.last_message_read_time or datetime(1900, 1, 1)
        return Message.query.filter_by(recipient=self).filter(Message.timestamp > last_read_time).count()

    def add_notification(self, name, data):
        self.notifications.filter_by(name=name).delete()
        n = Notification(name=name, payload_json=json.dumps(data), user=self)
        db.session.add(n)
        return n
    
    def __init__(self, **kwargs):
        super(User, self).__init__(**kwargs)
        if self.role is None:
            if self.email == app.config['ADMINS'][0]:
                self.role = Role.query.filter_by(name='Administrator').first()
            if self.role is None:
                self.role = Role.query.filter_by(default=True).first()

    def can(self, perm):
        return self.role is not None and self.role.has_permission(perm)

    def is_administrator(self):
        return self.can(Permission.ADMIN)
    @property
    def is_active(self):
        return self.active

    @is_active.setter
    def is_active(self, val):
        self.active = val

    
    
    comments = db.relationship('Comment', backref='author', lazy='dynamic')
    emp_events = db.relationship('emp_event', backref='member', lazy='dynamic')
    emp_records = db.relationship('emp_record', backref='member', lazy='dynamic')
    emp_visitor_events = db.relationship('emp_visitor_event', backref='related_person', lazy='dynamic')
    OTT_Notifies = db.relationship('OTT_Notify', backref='user', lazy='dynamic')
    sc_comments = db.relationship('scComment', backref='user', lazy='dynamic')
    sc_topics = db.relationship('scTopic', backref='user', lazy='dynamic')



class Comment(db.Model):
    __tablename__ = 'comments'
    id = db.Column(db.Integer, primary_key=True)
    body = db.Column(db.Text)
    body_html = db.Column(db.Text)
    timestamp = db.Column(db.DateTime, index=True, default=datetime.utcnow)
    disabled = db.Column(db.Boolean, default=False)
    author_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    post_id = db.Column(db.Integer, db.ForeignKey('posts.id'))

class AnonymousUser(AnonymousUserMixin):
    def can(self, permissions):
        return False
    def is_administrator(self):
        return False

class Permission:
    FOLLOW = 1
    COMMENT = 2
    WRITE = 4
    MODERATE = 8
    ADMIN = 16

class Role(db.Model):
    __tablename__ = 'roles'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(64), unique=True)
    default = db.Column(db.Boolean, default=False, index=True)
    permissions = db.Column(db.Integer)
    users = db.relationship('User', backref='role', lazy='dynamic')
    def __repr__(self):
        return '<Role %r>' % self.name
    def __init__(self, **kwargs):
        super(Role, self).__init__(**kwargs)
        if self.permissions is None:
            self.permissions = 0
    def has_permission(self, perm):
        return self.permissions & perm == perm
    def add_permission(self, perm):
        if not self.has_permission(perm):
            self.permissions += perm
    def remove_permission(self, perm):
        if self.has_permission(perm):
            self.permissions -= perm
    def reset_permissions(self):
        self.permissions = 0
    @staticmethod
    def insert_roles():
        roles = {
            'User': [Permission.FOLLOW, Permission.COMMENT, Permission.WRITE],
            'Manager': [Permission.FOLLOW, Permission.COMMENT,Permission.WRITE, Permission.MODERATE],
            'Administrator': [Permission.FOLLOW, Permission.COMMENT,Permission.WRITE, Permission.MODERATE,Permission.ADMIN],
        }
        default_role = 'User'
        for r in roles:
            role = Role.query.filter_by(name=r).first()
            if role is None:
                role = Role(name=r)
            role.reset_permissions()
            for perm in roles[r]:
                role.add_permission(perm)
            role.default = (role.name == default_role)
            db.session.add(role)
            db.session.commit()


class Post(db.Model):
    __tablename__ = 'posts'
    id = db.Column(db.Integer, primary_key=True)
    body = db.Column(db.String(140))
    timestamp = db.Column(db.DateTime, index=True, default=datetime.utcnow)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    comments = db.relationship('Comment', backref='post', lazy='dynamic')

    def __repr__(self):
        return '<Post {}>'.format(self.body)

class Message(db.Model):
    __tablename__ = 'messages'
    id = db.Column(db.Integer, primary_key=True)
    sender_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    recipient_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    body = db.Column(db.String(140))
    timestamp = db.Column(db.DateTime, index=True, default=datetime.utcnow)

    def __repr__(self):
        return '<Message {}>'.format(self.body)


class Notification(db.Model):
    __tablename__ = 'notifications'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(128), index=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    timestamp = db.Column(db.Numeric(20,2), index=True, default=time)
    payload_json = db.Column(db.Text)

    def get_data(self):
        print(self.payload_json)
        return json.loads(str(self.payload_json.encode().decode()))

class Department(db.Model):
    __tablename__ = 'departments'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(128), index=True)
    telegram_group = db.Column(db.String(140), default=None)
    members = db.relationship('User', backref='department', lazy='dynamic')

    def __repr__(self):
        return '<Department {}>'.format(self.name)

class Parameters(db.Model):
    __tablename__ = 'parameters'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(124), index=True)
    value = db.Column(db.String(248), default=None)

    def __repr__(self):
        return '<Parameter {}>'.format(self.name)

class AuthEmpty(db.Model):
    __tablename__ = 'authEmpty'
    id = db.Column(db.Integer, primary_key=True, index=True)
    field1 = db.Column(db.String(50))
    field2 = db.Column(db.String(50))

def init_account():
    app.app_context().push()
    uc = User.query.count()
    admin = 'admin'
    passwd = '12345678'
    email = 'lamvt@osbholding.com'
    if uc == 0:
        Role.insert_roles()
        db.session.commit()
        dept = Department(name='Admin')
        db.session.add(dept)
        db.session.commit()
        dept_id = dept.id
        u = User(username=admin, email=email, department_id=dept_id, confirmed=True, role_id=3)
        u.set_password(passwd)
        db.session.add(u)
        db.session.commit()
        u = User.query.first()
        u.role_id = 3
        db.session.commit()


from app import login
@login.user_loader
def load_user(id):
    return User.query.get(int(id))