__author__ = 'osb holding jsc'
import os, re
from flask import Flask, request
from flask_cors import CORS
from flask_bootstrap import Bootstrap
from config import Config
from flask import Blueprint

from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_login.login_manager import LoginManager
from flask_wtf.csrf import CSRFProtect

cors = CORS()
bootstrap = Bootstrap()
db = SQLAlchemy()
migrate = Migrate()
login = LoginManager()
csrf = CSRFProtect()
login.login_view = 'auth.login'
login.login_message = 'Please log in to access this page.'

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    cors.init_app(app)
    bootstrap.init_app(app)
    db.init_app(app)
    migrate.init_app(app, db)
    login.init_app(app)
    return app

app = create_app()

from app import models
from auth import models
from auth.auth_urls import auth as auth_blueprint
app.register_blueprint(auth_blueprint, url_prefix='/auth')
from app.api_urls import api_blueprint
app.register_blueprint(api_blueprint, url_prefix='/api')
from app.sc_urls import sc_blueprint
app.register_blueprint(sc_blueprint, url_prefix='/sc')
from app.cam_urls import seacomcam_blueprint
app.register_blueprint(seacomcam_blueprint, url_prefix='/seacomcam')
from cam.cam_url import cam as cam_blueprint
app.register_blueprint(cam_blueprint, url_prefix='/cam')

# Initialize automatic report scheduler
try:
    from libs.reports.scheduler import init_scheduler
    init_scheduler(app)
    app.logger.info("✅ Automatic report scheduler initialized successfully")
except Exception as e:
    app.logger.warning(f"⚠️ Could not initialize report scheduler: {e}")

# from auth import auth_urls

# This one for test only
from flask import render_template_string
from app.routes import *
@app.route('/welcome')
def welcome():
    _str = '''
        <!DOCTYPE html>
<html>
<head>
<link rel="icon" href="/static/favicon.ico" type="image/x-icon">
<title>Welcome to OSB Tango project</title>
</head>

<style>
body, html {
  height: 100%;
  margin: 0;
}

.bgimg {
  background-image: url('/static/sky.png');
  height: 100%;
  background-position: center;
  background-size: cover;
  position: relative;
  color: white;
  font-family: "Courier New", Courier, monospace;
  font-size: 25px;
}

.topleft {
  position: absolute;
  top: 0;
  left: 16px;
}

.bottomleft {
  position: absolute;
  bottom: 0;
  left: 16px;
}

.middle {
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  text-align: center;
}

.boxhead a {
    color: #FFFFFF;
    text-decoration: none;
}

hr {
  margin: auto;
  width: 40%;
}
</style>
<body>

<div class="bgimg">
  <div class="topleft">
    <p>OSB</p>
  </div>
  <div class="middle">
    <h1 style="color: darkgreen;">Tango: AI and IoT network</h1>
    <hr>
    <p style="color:darkslategrey;">
        <div class="boxhead">
  <h2>
    <span class="thisPage">From Home page to </span>
    <a href="auth" style="color:green;"><span class="otherPage">Auth page</span></a>
  </h2>
        </div>
    </p>
  </div>
  <div class="bottomleft">
    <p>R&D team</p>
  </div>
</div>

</body>
</html>
    '''
    return render_template_string(_str)
    pass
