# Plant Disease Detection Service
# Model: Custom CNN (Sequential)
# Input: 256x256 RGB image, normalized by /225.0 (as per training notebook)
# Output: 3 disease classes
import numpy as np
from PIL import Image
from backend.services.model_loader import model_store

# 3 disease classes matching training label order
DISEASE_CLASSES = [
    "Corn - Common Rust",
    "Potato - Early Blight",
    "Tomato - Bacterial Spot",
]

IMG_SIZE = (256, 256)


def predict_disease(image_path: str) -> dict:
    """Detect plant disease from an uploaded leaf image."""
    # Load and preprocess (matching training: cv2.resize + /225.0)
    img = Image.open(image_path).convert("RGB")
    img = img.resize(IMG_SIZE)
    img_array = np.array(img, dtype=np.float32) / 225.0  # match training normalization
    img_array = np.expand_dims(img_array, axis=0)

    # Predict
    predictions = model_store.disease_model.predict(img_array)
    predicted_idx = int(np.argmax(predictions[0]))
    confidence = float(predictions[0][predicted_idx]) * 100
    predicted_class = DISEASE_CLASSES[predicted_idx]

    all_probs = {
        DISEASE_CLASSES[i]: round(float(predictions[0][i]) * 100, 2)
        for i in range(len(DISEASE_CLASSES))
    }

    return {
        "success": True,
        "prediction": predicted_class,
        "confidence": round(confidence, 2),
        "details": {
            "disease": predicted_class,
            "confidence_percent": round(confidence, 2),
            "all_probabilities": all_probs,
        },
    }
