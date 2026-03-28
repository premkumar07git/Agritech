# Soil Classification Service
# Model: ResNet50-based (saved as mobilenet.h5)
# Input: 224x224 RGB image, rescaled to [0, 1]
# Output: 7 soil classes
import numpy as np
from PIL import Image
from backend.services.model_loader import model_store

# 7 soil classes (alphabetical order matching flow_from_directory)
SOIL_CLASSES = [
    "Alluvial Soil",
    "Black Soil",
    "Clay Soil",
    "Laterite Soil",
    "Red Soil",
    "Sand",
    "Silt",
]


IMG_SIZE = (224, 224)


def predict_soil(image_path: str) -> dict:
    """Classify soil type from an uploaded image."""
    # Load and preprocess image
    img = Image.open(image_path).convert("RGB")
    img = img.resize(IMG_SIZE)
    img_array = np.array(img, dtype=np.float32) / 255.0  # rescale to [0,1]
    img_array = np.expand_dims(img_array, axis=0)  # add batch dimension

    # Predict
    predictions = model_store.soil_model.predict(img_array)
    predicted_idx = int(np.argmax(predictions[0]))
    confidence = float(predictions[0][predicted_idx]) * 100
    predicted_class = SOIL_CLASSES[predicted_idx]

    # Build full results
    all_probs = {
        SOIL_CLASSES[i]: round(float(predictions[0][i]) * 100, 2)
        for i in range(len(SOIL_CLASSES))
    }

    # return {
    #     "success": True,
    #     "prediction": predicted_class,
    #     "confidence": round(confidence, 2),
    #     "details": {
    #         "soil_type": predicted_class,
    #         "confidence_percent": round(confidence, 2),
    #         "all_probabilities": all_probs,
    #     },
    # }
    return {
        "success": True,
        "prediction": predicted_class,
        "confidence": round(confidence, 2),
        "details": {
            "soil_type": predicted_class,
            "confidence_percent": round(confidence, 2),
            "all_probabilities": all_probs,
        },
    }