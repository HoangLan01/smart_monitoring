Smart Monitoring Platform

OVERVIEW

This project is a comprehensive monitoring system designed for maritime and remote equipment management, specifically focusing on Seacom operations. It integrates IoT data from Kingsat antennas, GNSS tracking, and camera systems for intelligent monitoring and reporting.

FEATURES

1. Real-time Monitoring
   - Kingsat Antenna status tracking (Online/Offline detection)
   - Vessel tracking using GNSS/GPS data
   - Integrated map view for vessel location and path tracking

2. Automated Reporting
   - Weekly Antenna Usage Reports (Excel format)
   - Automatically generated every Monday
   - Includes signal ON/OFF duration analysis
   - Manual generation via web interface supported

3. AI Integration
   - Face recognition capabilities using VGGFace
   - Integration with camera streams

4. Hardware Integration
   - Modbus TCP/RTU support
   - UDP communication for maritime devices

INSTALLATION

1. Prerequisites
   - Python 3.8 or higher
   - PostgreSQL or SQLite
   - MongoDB (for raw GNSS data logs)

2. Setup Virtual Environment
   python -m venv venv
   source venv/bin/activate  # Linux
   venv\Scripts\activate     # Windows

3. Install Dependencies
   pip install -r requirements.txt

4. SSL Certificate Setup
   Create cert.pem and key.pem for HTTPS support:
   mkcert -key-file key.pem -cert-file cert.pem localhost 127.0.0.1

CONFIGURATION

1. Environment Variables
   Configure your database URIs and secret keys in 'config.py'.
   
   Keys to update:
   - SECRET_KEY: Generate a new UUID hex string
   - REMEMBER_COOKIE_PATH: Set to your application path
   - SQLALCHEMY_DATABASE_URI: Your SQL database connection string

2. Database Initialization
   Run the following commands to initialize and update the database schema:
   flask db init
   flask db migrate
   flask db upgrade

USAGE

1. Running the Application
   Start the main Flask application:
   python auth.py

   The application integrates an automatic scheduler that runs in the background for report generation.

2. Accessing the System
   - Web Interface: http://localhost:5000 (default)
   - Admin Account: An admin account is automatically created on first login if none exists.

3. Antenna Reports
   - Navigate to /sc/antenna_reports to view and download weekly reports.
   - Reports are automatically saved to 'reports/antenna_usage/'.

TROUBLESHOOTING

1. Keras/VGGFace Issues on Windows
   If you encounter failures with VGGFace:
   1. pip uninstall keras
   2. pip install keras==2.6.0
   3. pip install keras==2.4.3

2. Modbus Testing
   To test Modbus connectivity:
   from libs.modbus.oModbusUtils import oModbusUtils
   oModbusUtils().Switch()

PROJECT STRUCTURE

- app/: Core Flask application logic and blueprints
- libs/: Shared libraries for Reports, Modbus, Kingsat, etc.
- reports/: Generated output files (excluded from git)
- static/: Web assets (CSS, JS, images)
- templates/: HTML templates