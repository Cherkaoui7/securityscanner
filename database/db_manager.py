import sqlite3
from typing import Optional, List
from config import SIGNATURE_DB, WHITELIST_DB, QUARANTINE_DB
from utils.logger import setup_logger

logger = setup_logger(__name__)

class DatabaseManager:
    def __init__(self):
        self.init_databases()

    def _create_connection(self, db_file: str) -> Optional[sqlite3.Connection]:
        try:
            conn = sqlite3.connect(db_file)
            return conn
        except sqlite3.Error as e:
            logger.error(f"Error connecting to database {db_file}: {e}")
            return None

    def init_databases(self):
        # Signatures DB
        conn = self._create_connection(SIGNATURE_DB)
        if conn:
            cursor = conn.cursor()
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS signatures (
                    hash TEXT PRIMARY KEY,
                    algorithm TEXT NOT NULL,
                    malware_name TEXT
                )
            """)
            conn.commit()
            conn.close()

        # Whitelist DB
        conn = self._create_connection(WHITELIST_DB)
        if conn:
            cursor = conn.cursor()
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS whitelist (
                    hash TEXT PRIMARY KEY,
                    algorithm TEXT NOT NULL,
                    reason TEXT
                )
            """)
            conn.commit()
            conn.close()
            
        # Quarantine DB
        conn = self._create_connection(QUARANTINE_DB)
        if conn:
            cursor = conn.cursor()
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS quarantine (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    original_path TEXT NOT NULL,
                    quarantine_path TEXT NOT NULL,
                    malware_name TEXT,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Add stats table to track total scanned
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS stats (
                    key TEXT PRIMARY KEY,
                    value INTEGER DEFAULT 0
                )
            """)
            cursor.execute("INSERT OR IGNORE INTO stats (key, value) VALUES ('total_scanned', 0)")
            conn.commit()
            conn.close()

    def is_known_malware(self, file_hash: str) -> Optional[str]:
        conn = self._create_connection(SIGNATURE_DB)
        if conn:
            cursor = conn.cursor()
            cursor.execute("SELECT malware_name FROM signatures WHERE hash = ?", (file_hash,))
            row = cursor.fetchone()
            conn.close()
            if row:
                return row[0]
        return None

    def is_whitelisted(self, file_hash: str) -> bool:
        conn = self._create_connection(WHITELIST_DB)
        if conn:
            cursor = conn.cursor()
            cursor.execute("SELECT 1 FROM whitelist WHERE hash = ?", (file_hash,))
            row = cursor.fetchone()
            conn.close()
            return row is not None
        return False

    def get_signature_count(self) -> int:
        conn = self._create_connection(SIGNATURE_DB)
        count = 0
        if conn:
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM signatures")
            row = cursor.fetchone()
            if row: count = row[0]
            conn.close()
        return count

    def get_quarantine_count(self) -> int:
        conn = self._create_connection(QUARANTINE_DB)
        count = 0
        if conn:
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM quarantine")
            row = cursor.fetchone()
            if row: count = row[0]
            conn.close()
        return count

    def increment_scanned_count(self):
        conn = self._create_connection(QUARANTINE_DB)
        if conn:
            cursor = conn.cursor()
            cursor.execute("UPDATE stats SET value = value + 1 WHERE key = 'total_scanned'")
            conn.commit()
            conn.close()

    def get_scanned_count(self) -> int:
        conn = self._create_connection(QUARANTINE_DB)
        count = 0
        if conn:
            cursor = conn.cursor()
            cursor.execute("SELECT value FROM stats WHERE key = 'total_scanned'")
            row = cursor.fetchone()
            if row: count = row[0]
            conn.close()
        return count
