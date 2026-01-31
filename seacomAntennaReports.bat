@echo off
REM Weekly Antenna Usage Report Generator for Windows
REM Add to Task Scheduler to run every Monday at midnight

cd /d %~dp0
call venv\Scripts\activate.bat
python seacomAntennaReports.py >> logs\antenna_reports.log 2>&1
