import os
import shutil
from datetime import datetime
from config import QUARANTINE_DIR
from database.db_manager import DatabaseManager
from utils.logger import setup_logger

logger = setup_logger(__name__)

class QuarantineManager:
    def __init__(self, db_manager: DatabaseManager):
        self.db_manager = db_manager
        self.key = 0xAA # Simple XOR key

    def quarantine_file(self, filepath: str, malware_name: str) -> bool:
        if not os.path.exists(filepath):
            return False

        filename = os.path.basename(filepath)
        timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
        quarantine_filename = f"{filename}.{timestamp}.qtn"
        quarantine_path = os.path.join(QUARANTINE_DIR, quarantine_filename)

        try:
            # Read, XOR encrypt, and write to quarantine directory
            with open(filepath, 'rb') as f_in:
                data = bytearray(f_in.read())
                
            for i in range(len(data)):
                data[i] ^= self.key
                
            with open(quarantine_path, 'wb') as f_out:
                f_out.write(data)

            # Record in database
            conn = self.db_manager._create_connection(self.db_manager.QUARANTINE_DB if hasattr(self.db_manager, 'QUARANTINE_DB') else os.path.join(QUARANTINE_DIR, '..', 'database', 'quarantine.db'))
            if conn:
                cursor = conn.cursor()
                cursor.execute("""
                    INSERT INTO quarantine (original_path, quarantine_path, malware_name)
                    VALUES (?, ?, ?)
                """, (filepath, quarantine_path, malware_name))
                conn.commit()
                conn.close()

            # Remove original file
            os.remove(filepath)
            logger.info(f"Successfully quarantined {filepath} as {quarantine_filename}")
            return True

        except Exception as e:
            logger.error(f"Failed to quarantine {filepath}: {e}")
            return False

    def get_quarantined_files(self) -> list:
        conn = self.db_manager._create_connection(self.db_manager.QUARANTINE_DB if hasattr(self.db_manager, 'QUARANTINE_DB') else os.path.join(QUARANTINE_DIR, '..', 'database', 'quarantine.db'))
        if not conn:
            return []
        cursor = conn.cursor()
        cursor.execute("SELECT id, original_path, quarantine_path, malware_name, timestamp FROM quarantine ORDER BY timestamp DESC")
        rows = cursor.fetchall()
        conn.close()
        
        files = []
        for r in rows:
            files.append({
                "id": r[0],
                "original_path": r[1],
                "quarantine_path": r[2],
                "malware_name": r[3],
                "timestamp": r[4]
            })
        return files

    def restore_file(self, quarantine_id: int) -> bool:
        conn = self.db_manager._create_connection(self.db_manager.QUARANTINE_DB if hasattr(self.db_manager, 'QUARANTINE_DB') else os.path.join(QUARANTINE_DIR, '..', 'database', 'quarantine.db'))
        if not conn:
            return False
            
        cursor = conn.cursor()
        cursor.execute("SELECT original_path, quarantine_path FROM quarantine WHERE id = ?", (quarantine_id,))
        row = cursor.fetchone()
        
        if not row:
            conn.close()
            return False
            
        original_path, quarantine_path = row
        
        if not os.path.exists(quarantine_path):
            # File is missing but record exists
            cursor.execute("DELETE FROM quarantine WHERE id = ?", (quarantine_id,))
            conn.commit()
            conn.close()
            return False
            
        try:
            # Read, XOR decrypt (same as encrypt), and write to original directory
            with open(quarantine_path, 'rb') as f_in:
                data = bytearray(f_in.read())
                
            for i in range(len(data)):
                data[i] ^= self.key
                
            # Ensure the directory exists just in case
            os.makedirs(os.path.dirname(original_path), exist_ok=True)
            with open(original_path, 'wb') as f_out:
                f_out.write(data)
                
            # Remove quarantine file
            os.remove(quarantine_path)
            
            # Remove DB record
            cursor.execute("DELETE FROM quarantine WHERE id = ?", (quarantine_id,))
            conn.commit()
            conn.close()
            
            logger.info(f"Successfully restored {original_path}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to restore quarantine ID {quarantine_id}: {e}")
            conn.close()
            return False

    def delete_file(self, quarantine_id: int) -> bool:
        conn = self.db_manager._create_connection(self.db_manager.QUARANTINE_DB if hasattr(self.db_manager, 'QUARANTINE_DB') else os.path.join(QUARANTINE_DIR, '..', 'database', 'quarantine.db'))
        if not conn:
            return False
            
        cursor = conn.cursor()
        cursor.execute("SELECT quarantine_path FROM quarantine WHERE id = ?", (quarantine_id,))
        row = cursor.fetchone()
        
        if not row:
            conn.close()
            return False
            
        quarantine_path = row[0]
        
        try:
            if os.path.exists(quarantine_path):
                os.remove(quarantine_path)
            
            cursor.execute("DELETE FROM quarantine WHERE id = ?", (quarantine_id,))
            conn.commit()
            conn.close()
            logger.info(f"Successfully deleted quarantine file entry {quarantine_id}")
            return True
        except Exception as e:
            logger.error(f"Failed to delete quarantine file ID {quarantine_id}: {e}")
            conn.close()
            return False
