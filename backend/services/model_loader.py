# Model loader - loads all ML models once at application startup
import os
import joblib
import numpy as np
from dotenv import load_dotenv

load_dotenv()

# Base directory (project root)
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


class ModelStore:
    """Singleton-style store that holds all loaded ML models."""

    def __init__(self):
        self.crop_yield_model = None
        self.crop_yield_unique_values = None
        self.crop_recommendation_model = None
        self.label_encoder_crop = None
        self.label_encoder_soil = None
        self.label_encoder_variety = None
        self.soil_model = None
        self.disease_model = None
        self.pest_model = None
        self._loaded = False

    def load_all(self):
        """Load all models from disk. Called once at startup."""
        if self._loaded:
            return

        print("[ModelStore] Loading all models...")

        # --- Crop Yield (pickle pipeline) ---
        path = os.path.join(BASE_DIR, os.getenv("CROP_YIELD_MODEL_PATH"))
        self.crop_yield_model = joblib.load(path)
        print("  -> Crop Yield model loaded")

        path = os.path.join(BASE_DIR, os.getenv("CROP_YIELD_UNIQUE_VALUES_PATH"))
        self.crop_yield_unique_values = joblib.load(path)
        print("  -> Crop Yield unique values loaded")

        # --- Crop Recommendation / NPK (pickle) ---
        path = os.path.join(BASE_DIR, os.getenv("CROP_RECOMMENDATION_MODEL_PATH"))
        self.crop_recommendation_model = joblib.load(path)
        print("  -> Crop Recommendation model loaded")

        path = os.path.join(BASE_DIR, os.getenv("LABEL_ENCODER_CROP_PATH"))
        self.label_encoder_crop = joblib.load(path)
        print("  -> Label encoder (crop) loaded")

        path = os.path.join(BASE_DIR, os.getenv("LABEL_ENCODER_SOIL_PATH"))
        self.label_encoder_soil = joblib.load(path)
        print("  -> Label encoder (soil) loaded")

        path = os.path.join(BASE_DIR, os.getenv("LABEL_ENCODER_VARIETY_PATH"))
        self.label_encoder_variety = joblib.load(path)
        print("  -> Label encoder (variety) loaded")

        # --- Soil Classification (Keras .h5) ---
        from tensorflow.keras.models import load_model
        path = os.path.join(BASE_DIR, os.getenv("SOIL_MODEL_PATH"))
        self.soil_model = load_model(path)
        print("  -> Soil Classification model loaded")

        # --- Plant Disease Detection (Keras .h5) ---
        path = os.path.join(BASE_DIR, os.getenv("DISEASE_MODEL_PATH"))
        self.disease_model = load_model(path)
        print("  -> Plant Disease model loaded")

        # --- Pest Detection (YOLOv8) ---
        from ultralytics import YOLO
        path = os.path.join(BASE_DIR, os.getenv("PEST_MODEL_PATH"))
        self.pest_model = YOLO(path)
        print("  -> Pest Detection model loaded")

        self._loaded = True
        print("[ModelStore] All models loaded successfully!")


# Global singleton instance
model_store = ModelStore()
