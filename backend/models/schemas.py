# Pydantic schemas for request/response validation
from pydantic import BaseModel, EmailStr
from typing import Optional


# --- Auth Schemas ---
class UserSignup(BaseModel):
    username: str
    email: str
    password: str


class UserLogin(BaseModel):
    username: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    username: str


# --- Crop Yield Prediction Schema ---
class CropYieldInput(BaseModel):
    crop: str
    crop_year: int
    season: str
    state: str
    area: float
    annual_rainfall: float
    fertilizer: float
    pesticide: float
    avg_temperature: float
    max_temperature: float
    min_temperature: float


# --- Crop Recommendation (NPK) Schema ---
class CropRecommendationInput(BaseModel):
    nitrogen: float
    phosphorus: float
    potassium: float
    temperature: float
    humidity: float
    ph_value: float
    rainfall: float
    soil_type: str
    variety: str


# --- Generic Prediction Response ---
class PredictionResponse(BaseModel):
    success: bool
    prediction: str
    confidence: Optional[float] = None
    details: Optional[dict] = None
