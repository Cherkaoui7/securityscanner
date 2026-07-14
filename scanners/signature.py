from database.db_manager import DatabaseManager
from utils.hashing import hash_file
from utils.logger import setup_logger

logger = setup_logger(__name__)

class SignatureScanner:
    def __init__(self, db_manager: DatabaseManager):
        self.db_manager = db_manager

    def scan_file(self, filepath: str) -> dict:
        """Scans a file against known signatures and whitelist."""
        hashes = hash_file(filepath)
        if "error" in hashes:
            logger.error(f"Failed to hash {filepath}: {hashes['error']}")
            return {"status": "error", "message": hashes["error"]}

        # Check whitelist first (MD5 and SHA256)
        if self.db_manager.is_whitelisted(hashes["md5"]) or self.db_manager.is_whitelisted(hashes["sha256"]):
            return {"status": "clean", "reason": "whitelisted"}

        # Check malware signatures
        malware_name = self.db_manager.is_known_malware(hashes["sha256"])
        if not malware_name:
            malware_name = self.db_manager.is_known_malware(hashes["md5"])

        if malware_name:
            return {
                "status": "malicious",
                "reason": "signature_match",
                "malware_name": malware_name,
                "hashes": hashes
            }

        return {"status": "clean", "hashes": hashes}
