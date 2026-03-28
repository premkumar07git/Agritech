# Crop Recommendation Service (NPK sensor model)
# Model: RandomForest classifier
# Features: Nitrogen, Phosphorus, Potassium, Temperature, Humidity,
#           pH_Value, Rainfall, Soil_Type (encoded), Variety (encoded)
import numpy as np
from backend.services.model_loader import model_store


def predict_crop(data: dict) -> dict:
    """Recommend a crop based on soil and weather parameters."""
    le_soil = model_store.label_encoder_soil
    le_variety = model_store.label_encoder_variety
    le_crop = model_store.label_encoder_crop
    model = model_store.crop_recommendation_model

    # Encode categorical inputs using the saved label encoders
    try:
        soil_encoded = le_soil.transform([data["soil_type"]])[0]
    except ValueError:
        return {"success": False, "prediction": "Unknown soil type", "details": {
            "valid_soil_types": le_soil.classes_.tolist()
        }}

    try:
        variety_encoded = le_variety.transform([data["variety"]])[0]
    except ValueError:
        return {"success": False, "prediction": "Unknown variety", "details": {
            "valid_varieties": le_variety.classes_.tolist()
        }}

    # Build feature array matching training order
    features = np.array([[
        data["nitrogen"],
        data["phosphorus"],
        data["potassium"],
        data["temperature"],
        data["humidity"],
        data["ph_value"],
        data["rainfall"],
        soil_encoded,
        variety_encoded,
    ]])

    prediction_encoded = model.predict(features)[0]
    probabilities = model.predict_proba(features)[0]
    predicted_crop = le_crop.inverse_transform([prediction_encoded])[0]
    confidence = float(np.max(probabilities)) * 100

    return {
        "success": True,
        "prediction": predicted_crop,
        "confidence": round(confidence, 2),
        "details": {
            "recommended_crop": predicted_crop,
            "confidence_percent": round(confidence, 2),
        },
    }


def get_npk_options() -> dict:
    """Return valid options for soil_type and variety dropdowns."""
    return {
        "soil_types": model_store.label_encoder_soil.classes_.tolist(),
        "varieties": model_store.label_encoder_variety.classes_.tolist(),
    }
