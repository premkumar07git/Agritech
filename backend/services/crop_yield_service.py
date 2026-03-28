# Crop Yield Prediction Service
# Model: XGBoost pipeline with OneHotEncoder preprocessor
# Features: Crop, Crop_Year, Season, State, Area, Annual_Rainfall,
#           Avg_Temperature, Max_Temperature, Min_Temperature,
#           Fertilizer_per_Hectare, Pesticide_per_Hectare, Region, Crop_Type
import pandas as pd
from backend.services.model_loader import model_store

# Mapping: State -> Region
STATE_TO_REGION = {
    "Assam": "North-East", "Meghalaya": "North-East", "Manipur": "North-East",
    "Mizoram": "North-East", "Nagaland": "North-East", "Tripura": "North-East",
    "Arunachal Pradesh": "North-East", "Sikkim": "North-East",
    "Uttar Pradesh": "North", "Punjab": "North", "Haryana": "North",
    "Himachal Pradesh": "North", "Uttarakhand": "North",
    "Jammu and Kashmir": "North", "Delhi": "North",
    "Tamil Nadu": "South", "Karnataka": "South", "Kerala": "South",
    "Andhra Pradesh": "South", "Telangana": "South", "Puducherry": "South",
    "West Bengal": "East", "Odisha": "East", "Bihar": "East",
    "Jharkhand": "East",
    "Rajasthan": "West", "Gujarat": "West", "Maharashtra": "West", "Goa": "West",
    "Madhya Pradesh": "Central", "Chhattisgarh": "Central",
}

# Mapping: Crop -> Crop_Type
CROP_TO_TYPE = {
    "Rice": "Cereal", "Wheat": "Cereal", "Maize": "Cereal", "Bajra": "Cereal",
    "Jowar": "Cereal", "Ragi": "Cereal", "Small millets": "Cereal",
    "Paddy": "Cereal",
    "Arhar/Tur": "Pulse", "Gram": "Pulse", "Moong(Green Gram)": "Pulse",
    "Urad": "Pulse",
    "Sesamum": "Oilseed", "Linseed": "Oilseed", "Castor seed": "Oilseed",
    "Rapeseed &Mustard": "Oilseed", "Sunflower": "Oilseed",
    "Niger seed": "Oilseed", "Safflower": "Oilseed", "Soyabean": "Oilseed",
    "Cotton(lint)": "Cash Crop", "Jute": "Cash Crop", "Mesta": "Cash Crop",
    "Tobacco": "Cash Crop", "Dry chillies": "Cash Crop", "Onion": "Cash Crop",
    "Potato": "Cash Crop", "Sugarcane": "Cash Crop",
}


def predict_crop_yield(data: dict) -> dict:
    """Predict crop yield given input parameters.

    Returns dict with predicted yield and the unique dropdown options.
    """
    # Compute engineered features
    area = data["area"]
    fertilizer_per_hectare = data["fertilizer"] / (area + 1)
    pesticide_per_hectare = data["pesticide"] / (area + 1)
    region = STATE_TO_REGION.get(data["state"], "Central")
    crop_type = CROP_TO_TYPE.get(data["crop"], "Cereal")

    # Build DataFrame matching the pipeline's expected columns
    df = pd.DataFrame([{
        "Crop": data["crop"],
        "Crop_Year": data["crop_year"],
        "Season": data["season"],
        "State": data["state"],
        "Area": area,
        "Annual_Rainfall": data["annual_rainfall"],
        "Avg_Temperature": data["avg_temperature"],
        "Max_Temperature": data["max_temperature"],
        "Min_Temperature": data["min_temperature"],
        "Fertilizer_per_Hectare": fertilizer_per_hectare,
        "Pesticide_per_Hectare": pesticide_per_hectare,
        "Region": region,
        "Crop_Type": crop_type,
    }])

    prediction = model_store.crop_yield_model.predict(df)[0]
    return {
        "success": True,
        "prediction": f"{float(prediction):.2f}",
        "details": {
            "yield_value": float(prediction),
            "unit": "kg/hectare",
            "region": region,
            "crop_type": crop_type,
        },
    }


def get_unique_values() -> dict:
    """Return dropdown options for the crop yield form."""
    return model_store.crop_yield_unique_values
