import os
import yara
from config import RULES_DIR
from utils.logger import setup_logger

logger = setup_logger(__name__)

class YaraScanner:
    def __init__(self):
        self.rules = self._compile_rules()

    def _compile_rules(self):
        rule_files = {}
        if not RULES_DIR.exists():
            return None

        for root, _, files in os.walk(RULES_DIR):
            for file in files:
                if file.endswith('.yar') or file.endswith('.yara'):
                    path = os.path.join(root, file)
                    rule_files[file] = path

        if not rule_files:
            logger.warning("No YARA rules found.")
            return None

        try:
            return yara.compile(filepaths=rule_files)
        except yara.Error as e:
            logger.error(f"Failed to compile YARA rules: {e}")
            return None

    def scan_file(self, filepath: str) -> dict:
        if not self.rules:
            return {"status": "error", "message": "No YARA rules loaded"}

        try:
            matches = self.rules.match(filepath)
            if matches:
                return {
                    "status": "malicious",
                    "reason": "yara_match",
                    "matches": [str(m) for m in matches]
                }
            return {"status": "clean"}
        except yara.Error as e:
            logger.error(f"YARA scan error on {filepath}: {e}")
            return {"status": "error", "message": str(e)}
