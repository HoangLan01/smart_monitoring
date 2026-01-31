# Help
# remember to change SECRET_KEY and REMEMBER_COOKIE_PATH
# SECRET_KEY
#   can create one by python
#   import uuid
#   uuid.uuid4().hex
    SECRET_KEY = '724b6106114c40cc8f0ce6e264de6be0'
# REMEMBER_COOKIE_PATH   
    REMEMBER_COOKIE_PATH = '/app_name'
# del all file in avatar folder
    auth/static/auth/avatars
# Tạo cơ sở dữ liệu
flask db init
flask db migrate
flask db upgrade
flask db stamp head

# Cấu hình database
config.Config.SQLALCHEMY_DATABASE_URI

# chạy mặc định
python auth.py

# Tài khoản admin tự tạo khi chưa có
Hàm init_account được khai báo trong auth.models; khi login sẽ kiểm tra đã có tài khoản chưa. Chỉ tạo 1 lần

# Tích hợp: 
Sửa lại app.__init__.py

# Khởi Tạo file cert.pem và key.pem
##### trên ubuntu
sudo mkcert -key-file key.pem -cert-file cert.pem localhost 127.0.0.1
##### trên windows
mkcert -key-file key.pem -cert-file cert.pem localhost 127.0.0.1
# test modbus
from libs.modbus.oModbusUtils import oModbusUtils
oModbusUtils().Switch()
# Test thư viện vggface
from keras_vggface.vggface import VGGFace
trường hợp failure (khi chạy trên Windows)
step 1. pip uninstall keras
step 2. pip install keras==2.6.0
step 3. pip install keras==2.4.3