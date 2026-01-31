from flask_avatars import Avatars
from flask_mail import Mail
from app import app, db
from auth.config import authConfig
avatars = Avatars()
avatars.init_app(app)
mail = Mail()
mail.init_app(app)
app.config['UPLOAD_FOLDER'] = authConfig.UPLOAD_FOLDER
app.config['AVATARS_SAVE_PATH'] = authConfig.AVATARS_SAVE_PATH
app.config['AVATARS_SIZE_TUPLE'] = authConfig.AVATARS_SIZE_TUPLE
app.config['ITEMS_PER_PAGE'] = authConfig.ITEMS_PER_PAGE

app.config['MAIL_SERVER']=authConfig.MAIL_SERVER
app.config['MAIL_PORT'] =authConfig.MAIL_PORT
app.config['MAIL_USERNAME'] = authConfig.MAIL_USERNAME
app.config['MAIL_PASSWORD'] = authConfig.MAIL_PASSWORD
app.config['MAIL_USE_TLS'] = authConfig.MAIL_USE_TLS
app.config['MAIL_USE_SSL'] = authConfig.MAIL_USE_SSL


