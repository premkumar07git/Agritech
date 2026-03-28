"""
Chatbot API Routes
Context-aware agricultural chatbot powered by Gemini AI
"""
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from typing import Optional, Dict, Any, List

from backend.auth.jwt_handler import get_current_user
from backend.models.user import User
from backend.services.gemini_service import generate_response, get_quick_suggestions

router = APIRouter(prefix="/api/chat", tags=["Chatbot"])


class ChatMessage(BaseModel):
    """Request model for chat messages."""
    message: str
    context: Optional[Dict[str, Any]] = None


class ChatResponse(BaseModel):
    """Response model for chat."""
    success: bool
    bot: str
    suggestions: Optional[List[str]] = None


class SuggestionsRequest(BaseModel):
    """Request model for getting suggestions."""
    context: Optional[Dict[str, Any]] = None


@router.post("", response_model=ChatResponse)
@router.post("/", response_model=ChatResponse)
async def chat(data: ChatMessage, _user: User = Depends(get_current_user)):
    """
    Send a message to AgriBot and get a context-aware response.
    """
    if not data.message or not data.message.strip():
        raise HTTPException(status_code=400, detail="Message cannot be empty")

    try:
        # Generate AI response with context
        bot_response = generate_response(data.message, data.context)

        # Get contextual suggestions for follow-up questions
        suggestions = get_quick_suggestions(data.context)

        return ChatResponse(
            success=True,
            bot=bot_response,
            suggestions=suggestions
        )
    except Exception as e:
        print(f"[Chat API Error] {str(e)}")
        # Return error as a valid response instead of HTTP error
        return ChatResponse(
            success=True,
            bot=f"Sorry, I encountered an error processing your request. Please try again. ({str(e)[:50]})",
            suggestions=["How can I help you?", "Tell me about your farm"]
        )


@router.post("/suggestions")
async def get_suggestions(
    data: SuggestionsRequest,
    _user: User = Depends(get_current_user)
):
    """
    Get contextual quick suggestion buttons based on prediction results.
    """
    try:
        suggestions = get_quick_suggestions(data.context)
        return {
            "success": True,
            "suggestions": suggestions
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/health")
async def chat_health():
    """Check if the chat service is available."""
    import os
    api_key = os.getenv("GEMINI_API_KEY")
    return {
        "status": "healthy" if api_key else "degraded",
        "gemini_configured": bool(api_key),
        "message": "Chat service ready" if api_key else "GEMINI_API_KEY not configured"
    }
