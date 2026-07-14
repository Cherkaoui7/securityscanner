import pefile
import math
from utils.logger import setup_logger

logger = setup_logger(__name__)

class FeatureExtractor:
    def extract_pe_features(self, filepath: str) -> dict:
        """Extracts static features from a PE file for ML prediction."""
        features = {
            'entropy': 0.0,
            'num_sections': 0,
            'num_imports': 0,
            'size': 0,
            'is_valid': 0
        }
        
        try:
            with open(filepath, 'rb') as f:
                data = f.read()
                features['size'] = len(data)
                features['entropy'] = self._calculate_entropy(data)
            
            pe = pefile.PE(filepath)
            features['is_valid'] = 1
            features['num_sections'] = len(pe.sections)
            
            num_imports = 0
            if hasattr(pe, 'DIRECTORY_ENTRY_IMPORT'):
                for entry in pe.DIRECTORY_ENTRY_IMPORT:
                    num_imports += len(entry.imports)
            features['num_imports'] = num_imports
            
            pe.close()
            
        except Exception as e:
            # Not a PE file or corrupted
            pass
            
        return features

    def _calculate_entropy(self, data: bytes) -> float:
        if not data:
            return 0.0
        entropy = 0
        for x in range(256):
            p_x = float(data.count(x)) / len(data)
            if p_x > 0:
                entropy += - p_x * math.log(p_x, 2)
        return entropy
