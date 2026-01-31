from app import app, db
FLASK_RUN_HOST = '0.0.0.0'
if __name__ == '__main__':
   #app.run(host=FLASK_RUN_HOST, port=443, debug=True, ssl_context=('cert.pem', 'key.pem'))
   app.run(host='0.0.0.0', port=80, debug=True)
