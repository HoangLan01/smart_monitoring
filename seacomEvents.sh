#!/bin/bash
echo Starting Flask example app.
cd /opt/seacom
source venv/bin/activate
#gunicorn -b 0.0.0.0:80 heroku:app -w 2
python seacomEvents.py 

