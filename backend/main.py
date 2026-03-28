# AgriTech AI Platform - FastAPI Application Entry Point
import os
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from dotenv import load_dotenv

# Load environment variables first (use explicit path)
_env_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".env")
load_dotenv(_env_path)
print(f"[Config] Loading .env from: {_env_path}")

# Debug: Check if Gemini API key is loaded
_gemini_key = os.getenv("GEMINI_API_KEY")
if _gemini_key:
    print(f"[Config] GEMINI_API_KEY loaded: {_gemini_key[:10]}...{_gemini_key[-4:]}")
else:
    print("[WARNING] GEMINI_API_KEY not found in environment!")

from backend.database.connection import engine, Base
from backend.services.model_loader import model_store
from backend.routes.auth_routes import router as auth_router
from backend.routes.prediction_routes import router as prediction_router
from backend.routes.chatbot import router as chatbot_router

# Get base directories
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FRONTEND_DIR = os.path.join(BASE_DIR, "frontend")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup: create DB tables and load all ML models once."""
    print("=" * 60)
    print("  AgriTech AI Platform - Starting Up")
    print("=" * 60)

    # Create database tables
    Base.metadata.create_all(bind=engine)
    print("[Startup] SQLite database tables created.")

    # Load all ML models into memory
    try:
        model_store.load_all()
    except Exception as e:
        print(f"[ERROR] Failed to load models: {e}")
        raise

    print("=" * 60)
    print("  Server ready at http://localhost:8000")
    print("  API docs at http://localhost:8000/docs")
    print("=" * 60)

    yield  # Application runs here

    print("[Shutdown] Application shutting down.")


app = FastAPI(
    title="AgriTech AI Platform",
    description="""
## AI-Powered Agriculture Prediction Platform

This platform provides 5 ML-based prediction services:

1. **Crop Yield Prediction** - Predict yield based on agricultural parameters
2. **Crop Recommendation** - Get recommended crops based on NPK sensor data
3. **Soil Classification** - Classify soil type from image (7 classes)
4. **Plant Disease Detection** - Detect plant diseases from leaf images (3 classes)
5. **Pest Detection** - Detect pests in images using YOLOv8 (3 classes)

### Authentication
All prediction endpoints require JWT authentication. Use `/api/signup` and `/api/login` to get a token.
    """,
    version="1.0.0",
    lifespan=lifespan,
)

# Enable CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register API routes
app.include_router(auth_router)
app.include_router(prediction_router)
app.include_router(chatbot_router)


# ─── Health Check ────────────────────────────────────────────────────
@app.get("/api/health", tags=["Health"])
async def health_check():
    """Check if the API and all models are loaded."""
    return {
        "status": "healthy",
        "models_loaded": model_store._loaded,
        "available_endpoints": [
            "/api/signup - Register new user",
            "/api/login - Login and get JWT token",
            "/api/predict/crop-yield - Predict crop yield",
            "/api/predict/crop-yield/options - Get dropdown options",
            "/api/predict/crop - Recommend crop (NPK)",
            "/api/predict/crop/options - Get soil/variety options",
            "/api/predict/soil - Classify soil from image",
            "/api/predict/disease - Detect plant disease",
            "/api/predict/pest - Detect pests (YOLOv8)",
            "/api/chat - AgriBot AI chatbot",
        ]
    }


# ─── Serve static frontend files ─────────────────────────────────────
# Only mount if directories exist
if os.path.exists(os.path.join(FRONTEND_DIR, "css")):
    app.mount("/css", StaticFiles(directory=os.path.join(FRONTEND_DIR, "css")), name="css")
if os.path.exists(os.path.join(FRONTEND_DIR, "js")):
    app.mount("/js", StaticFiles(directory=os.path.join(FRONTEND_DIR, "js")), name="js")
if os.path.exists(os.path.join(FRONTEND_DIR, "assets")):
    app.mount("/assets", StaticFiles(directory=os.path.join(FRONTEND_DIR, "assets")), name="assets")


# ─── Frontend page routes ────────────────────────────────────────────
@app.get("/", tags=["Frontend"])
async def serve_landing():
    """Serve the landing page."""
    index_path = os.path.join(FRONTEND_DIR, "templates", "index.html")
    if os.path.exists(index_path):
        return FileResponse(index_path)
    return {"message": "Welcome to AgriTech AI Platform API", "docs": "/docs"}


@app.get("/login", tags=["Frontend"])
async def serve_login():
    """Serve the login page."""
    login_path = os.path.join(FRONTEND_DIR, "templates", "login.html")
    if os.path.exists(login_path):
        return FileResponse(login_path)
    raise HTTPException(status_code=404, detail="Login page not found")


@app.get("/signup", tags=["Frontend"])
async def serve_signup():
    """Serve the signup page."""
    signup_path = os.path.join(FRONTEND_DIR, "templates", "signup.html")
    if os.path.exists(signup_path):
        return FileResponse(signup_path)
    raise HTTPException(status_code=404, detail="Signup page not found")


@app.get("/dashboard", tags=["Frontend"])
async def serve_dashboard():
    """Serve the main dashboard page."""
    dashboard_path = os.path.join(FRONTEND_DIR, "templates", "dashboard.html")
    if os.path.exists(dashboard_path):
        return FileResponse(dashboard_path)
    raise HTTPException(status_code=404, detail="Dashboard page not found")


@app.get("/results", tags=["Frontend"])
async def serve_results():
    """Serve the results page with chatbot."""
    results_path = os.path.join(FRONTEND_DIR, "templates", "result.html")
    if os.path.exists(results_path):
        return FileResponse(results_path)
    raise HTTPException(status_code=404, detail="Results page not found")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("backend.main:app", host="0.0.0.0", port=8000, reload=True)
