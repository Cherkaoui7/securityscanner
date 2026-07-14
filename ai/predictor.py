import os
import pickle
import numpy as np
import lightgbm as lgb
from ai.features import FeatureExtractor
from utils.logger import setup_logger

logger = setup_logger(__name__)

MODEL_PATH = os.path.join(os.path.dirname(__file__), 'model.pkl')

class Predictor:
    def __init__(self):
        self.extractor = FeatureExtractor()
        self.model = self._load_or_train_model()

    def _load_or_train_model(self):
        if os.path.exists(MODEL_PATH):
            try:
                with open(MODEL_PATH, 'rb') as f:
                    return pickle.load(f)
            except Exception as e:
                logger.error(f"Failed to load ML model: {e}")
        
        # Train a dummy model if none exists
        logger.info("Training dummy LightGBM model for Heuristics...")
        return self._train_dummy_model()

    def _train_dummy_model(self):
        # Features: [entropy, num_sections, num_imports, size, is_valid]
        # Label: 0 (benign), 1 (malicious)
        # We will create a small synthetic dataset where high entropy and many imports correlate with malware
        
        X_train = np.array([
            [5.5, 4, 50, 102400, 1],   # Benign 1
            [6.1, 5, 120, 250000, 1],  # Benign 2
            [7.8, 3, 20, 50000, 1],    # Malware 1 (High entropy, packed)
            [7.5, 2, 5, 20000, 1],     # Malware 2 (High entropy)
            [4.0, 3, 10, 10000, 1]     # Benign 3
        ])
        y_train = np.array([0, 0, 1, 1, 0])
        
        clf = lgb.LGBMClassifier(n_estimators=10, silent=True)
        clf.fit(X_train, y_train)
        
        try:
            with open(MODEL_PATH, 'wb') as f:
                pickle.dump(clf, f)
        except Exception as e:
            logger.error(f"Failed to save dummy model: {e}")
            
        return clf

    def predict(self, filepath: str) -> dict:
        features_dict = self.extractor.extract_pe_features(filepath)
        
        if not features_dict['is_valid']:
            return {"status": "clean", "message": "Not a valid PE file, AI skipped"}
            
        # Convert dictionary to array in the expected order
        X = np.array([[
            features_dict['entropy'],
            features_dict['num_sections'],
            features_dict['num_imports'],
            features_dict['size'],
            features_dict['is_valid']
        ]])
        
        try:
            prob = self.model.predict_proba(X)[0][1] # Probability of class 1 (malicious)
            
            if prob > 0.7:
                return {
                    "status": "suspicious",
                    "reason": "ai_heuristic",
                    "probability": prob
                }
            return {"status": "clean", "probability": prob}
            
        except Exception as e:
            logger.error(f"AI Prediction failed for {filepath}: {e}")
            return {"status": "error", "message": str(e)}
