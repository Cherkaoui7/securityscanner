import math
from config import MAX_ENTROPY_THRESHOLD, MIN_ENTROPY_THRESHOLD
from utils.logger import setup_logger

logger = setup_logger(__name__)

class EntropyScanner:
    def calculate_entropy(self, filepath: str) -> float:
        """Calculates Shannon entropy of a file."""
        try:
            with open(filepath, 'rb') as f:
                data = f.read()
            
            if not data:
                return 0.0

            entropy = 0
            for x in range(256):
                p_x = float(data.count(x)) / len(data)
                if p_x > 0:
                    entropy += - p_x * math.log(p_x, 2)
            
            return entropy
        except Exception as e:
            logger.error(f"Failed to calculate entropy for {filepath}: {e}")
            return 0.0

    def scan_file(self, filepath: str) -> dict:
        entropy = self.calculate_entropy(filepath)
        
        if entropy == 0.0:
            return {"status": "error", "message": "Failed to read file or file is empty"}

        if entropy > MAX_ENTROPY_THRESHOLD:
            return {
                "status": "suspicious",
                "reason": "high_entropy",
                "entropy": entropy,
                "message": "File is highly encrypted or packed"
            }
        
        return {
            "status": "clean",
            "entropy": entropy
        }
