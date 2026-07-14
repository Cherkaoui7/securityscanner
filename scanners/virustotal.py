import os
import requests
from utils.logger import setup_logger
from utils.hashing import hash_file

logger = setup_logger(__name__)

class VirusTotalScanner:
    def __init__(self):
        # Allow passing API key via environment variable
        self.api_key = os.environ.get("VT_API_KEY", "91a90b535a4909cd5a8e38a57cab431d3946ad7eaeec7c86f65fe5ebc1984990")
        self.base_url = "https://www.virustotal.com/api/v3"
        self.headers = {
            "accept": "application/json",
            "x-apikey": self.api_key
        }

    def scan_file(self, filepath: str) -> dict:
        if not self.api_key:
            return {"status": "skipped", "message": "No API key"}

        try:
            hashes = hash_file(filepath)
            sha256 = hashes.get("sha256")
            
            if not sha256:
                return {"status": "error", "message": "Failed to hash file"}

            url = f"{self.base_url}/files/{sha256}"
            response = requests.get(url, headers=self.headers, timeout=5)

            if response.status_code == 200:
                data = response.json()
                stats = data.get("data", {}).get("attributes", {}).get("last_analysis_stats", {})
                malicious = stats.get("malicious", 0)
                suspicious = stats.get("suspicious", 0)
                
                if malicious > 0 or suspicious > 0:
                    return {
                        "status": "suspicious",
                        "reason": "virustotal",
                        "malicious_votes": malicious,
                        "suspicious_votes": suspicious
                    }
                return {"status": "clean"}
            
            elif response.status_code == 404:
                return {"status": "clean", "message": "File not found in VT database"}
            elif response.status_code == 401:
                return {"status": "error", "message": "Invalid VT API Key"}
            else:
                return {"status": "error", "message": f"VT API returned {response.status_code}"}

        except Exception as e:
            logger.error(f"VirusTotal scan failed for {filepath}: {e}")
            return {"status": "error", "message": str(e)}
