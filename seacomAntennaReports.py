"""
Scheduled script for generating weekly antenna usage reports
Run this script via cron/Task Scheduler every Monday at midnight
"""

import sys
import os

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from libs.reports.antenna_usage_report import main

if __name__ == '__main__':
    sys.exit(main())
