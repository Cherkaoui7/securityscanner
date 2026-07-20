import os
from pathlib import Path

import sys

# Base Paths
if getattr(sys, 'frozen', False):
    BASE_DIR = Path(sys.executable).resolve().parent
else:
    BASE_DIR = Path(__file__).resolve().parent
DATABASE_DIR = BASE_DIR / "database"
LOGS_DIR = BASE_DIR / "logs"
RULES_DIR = BASE_DIR / "rules"
QUARANTINE_DIR = BASE_DIR / "quarantine"
REPORTS_DIR = BASE_DIR / "reports"

# Database Files
SIGNATURE_DB = DATABASE_DIR / "signatures.db"
WHITELIST_DB = DATABASE_DIR / "whitelist.db"
QUARANTINE_DB = DATABASE_DIR / "quarantine.db"

# Scanner configuration
MAX_FILE_SIZE_MB = 100
MAX_ENTROPY_THRESHOLD = 7.3
MIN_ENTROPY_THRESHOLD = 6.0

# Supported Extensions for Script Scanner
SUPPORTED_SCRIPTS = [".py", ".ps1", ".bat", ".cmd", ".vbs", ".js", ".hta"]
# Supported Office Documents for Macro Scanner
SUPPORTED_MACROS = [".docm", ".xlsm", ".pptm"]

# Ensure essential directories exist
for directory in [DATABASE_DIR, LOGS_DIR, RULES_DIR, QUARANTINE_DIR, REPORTS_DIR]:
    directory.mkdir(exist_ok=True, parents=True)
