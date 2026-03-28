# Prediction routes for all 5 ML models
import os
import uuid
import shutil
from fastapi import APIRouter, Depends, UploadFile, File, HTTPException

from backend.auth.jwt_handler import get_current_user
from backend.models.user import User
from backend.models.schemas import CropYieldInput, CropRecommendationInput
from backend.services.crop_yield_service import predict_crop_yield, get_unique_values
from backend.services.crop_recommendation_service import predict_crop, get_npk_options
from backend.services.soil_service import predict_soil
from backend.services.disease_service import predict_disease
from backend.services.pest_service import predict_pest

router = APIRouter(prefix="/api/predict", tags=["Predictions"])

UPLOAD_DIR = os.getenv("UPLOAD_DIR", "backend/uploads")


def _save_upload(file: UploadFile) -> str:
    """Save an uploaded file to disk and return its path."""
    os.makedirs(UPLOAD_DIR, exist_ok=True)
    ext = os.path.splitext(file.filename)[1] if file.filename else ".jpg"
    filename = f"{uuid.uuid4().hex}{ext}"
    filepath = os.path.join(UPLOAD_DIR, filename)
    with open(filepath, "wb") as f:
        shutil.copyfileobj(file.file, f)
    return filepath


def _cleanup(filepath: str):
    """Remove temporary file after processing."""
    try:
        if os.path.exists(filepath):
            os.remove(filepath)
    except OSError:
        pass


# ─── Crop Yield Prediction ──────────────────────────────────────────
@router.post("/crop-yield")
def crop_yield(data: CropYieldInput, _user: User = Depends(get_current_user)):
    """Predict crop yield based on agricultural parameters."""
    try:
        result = predict_crop_yield(data.model_dump())
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Prediction error: {str(e)}")


@router.get("/crop-yield/options")
def crop_yield_options(_user: User = Depends(get_current_user)):
    """Get dropdown options (crops, seasons, states) for crop yield form."""
    try:
        return {"success": True, "options": get_unique_values()}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ─── Crop Recommendation (NPK) ──────────────────────────────────────
@router.post("/crop")
def crop_recommendation(
    data: CropRecommendationInput, _user: User = Depends(get_current_user)
):
    """Recommend a crop based on NPK sensor and weather data."""
    try:
        result = predict_crop(data.model_dump())
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Prediction error: {str(e)}")


@router.get("/crop/options")
def crop_options(_user: User = Depends(get_current_user)):
    """Get valid soil types and varieties for the NPK form."""
    try:
        return {"success": True, "options": get_npk_options()}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ─── Soil Classification (Image) ────────────────────────────────────
@router.post("/soil")
async def soil_classification(
    file: UploadFile = File(...), _user: User = Depends(get_current_user)
):
    """Classify soil type from an uploaded image."""
    if not file.content_type or not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="File must be an image")

    filepath = _save_upload(file)
    try:
        result = predict_soil(filepath)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Prediction error: {str(e)}")
    finally:
        _cleanup(filepath)


# ─── Plant Disease Detection (Image) ────────────────────────────────
@router.post("/disease")
async def disease_detection(
    file: UploadFile = File(...), _user: User = Depends(get_current_user)
):
    """Detect plant disease from an uploaded leaf image."""
    if not file.content_type or not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="File must be an image")

    filepath = _save_upload(file)
    try:
        result = predict_disease(filepath)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Prediction error: {str(e)}")
    finally:
        _cleanup(filepath)


# ─── Pest Detection (Image / YOLOv8) ────────────────────────────────
@router.post("/pest")
async def pest_detection(
    file: UploadFile = File(...), _user: User = Depends(get_current_user)
):
    """Detect pests in an uploaded image using YOLOv8."""
    if not file.content_type or not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="File must be an image")

    filepath = _save_upload(file)
    try:
        result = predict_pest(filepath)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Prediction error: {str(e)}")
    finally:
        _cleanup(filepath)
