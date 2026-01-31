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
import os
from pathlib import Path
try:
    basedir = os.path.abspath(os.path.dirname(__file__))
except:
    basedir = os.getcwd()

_basedir = Path(basedir).parent

from auth.config import static_folder, template_folder
cam = Blueprint('cam', __name__, template_folder='templates', static_folder='static')

@cam.route('/')
def index():
    return render_template('cam/about.html')
@cam.route('/images/<path:pars>', methods=['GET', 'POST'])
def images(pars):
    params = str(pars).split('/')
    _file = os.path.join(str(_basedir),'cam','static','cam', 'images')
    for _str in params:
        _file = os.path.join(_file, _str)
    if os.path.exists(_file):
        return send_file(_file)
    else:
        _file = os.path.join(str(_basedir),'cam','static','cam', 'images','no_image.png')
        return send_file(_file)