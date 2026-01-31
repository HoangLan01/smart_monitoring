#!/bin/bash
echo Starting Flask example app.
cd /opt/seacom
source venv/bin/activate
#gunicorn -b 0.0.0.0:80 heroku:app -w 2
#gunicorn --keyfile /opt/seacom/seacomcam_com_key.crt --certfile /opt/seacom/seacomcam_com_cert.pem heroku:app -b 0.0.0.0:443 -w 4 --reload --log-level debug --timeout 120
# gunicorn --keyfile /opt/seacom/seacomcam_com_key.crt --certfile /opt/seacom/seacomcam_com_cert.pem heroku:app -b 0.0.0.0:443 -w 4 --reload --timeout 300 --worker-connections 300  --limit-request-line 10240
gunicorn seacomPico:app -b 0.0.0.0:8000
