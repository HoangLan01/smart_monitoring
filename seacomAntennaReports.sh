#!/bin/bash
# Weekly Antenna Usage Report Generator
# Add to crontab: 0 0 * * 1 /path/to/seacomAntennaReports.sh

cd "$(dirname "$0")"
source venv/bin/activate
python seacomAntennaReports.py >> logs/antenna_reports.log 2>&1
