"""
Gemini AI Service for AgriTech Chatbot
Context-aware agricultural assistant powered by Google Gemini
"""
import os
from typing import Optional
from google import genai

# Lazy-load client to ensure .env is loaded first
_client = None


def get_client():
    """Get or create the Gemini client (lazy initialization)."""
    global _client
    if _client is None:
        api_key = os.getenv("GEMINI_API_KEY")
        print(f"[Gemini] API Key found: {bool(api_key)}")
        if api_key:
            try:
                _client = genai.Client(api_key=api_key)
                print("[Gemini] Client created successfully")
            except Exception as e:
                print(f"[Gemini] Failed to create client: {e}")
    return _client


def generate_response(user_message: str, context: Optional[dict] = None) -> str:
    """
    Generate AI response using Gemini with optional agricultural context.

    Args:
        user_message: The user's question or message
        context: Optional dict containing prediction results from 5 models:
                 - crop_yield: Predicted yield results
                 - crop_recommendation: Recommended crop
                 - soil_classification: Soil type detected
                 - disease_detection: Plant disease detected
                 - pest_detection: Pests detected

    Returns:
        AI-generated response string
    """
    client = get_client()
    if not client:
        return "Error: GEMINI_API_KEY not configured. Please set it in your .env file."

    if context:
        # Build context-aware prompt with all 5 model outputs
        context_parts = []

        if context.get("crop_yield"):
            cy = context["crop_yield"]
            context_parts.append(f"""
Crop Yield Prediction:
- Crop: {cy.get('crop', 'N/A')}
- Predicted Yield: {cy.get('prediction', 'N/A')}
- Season: {cy.get('season', 'N/A')}
- State: {cy.get('state', 'N/A')}
- Area: {cy.get('area', 'N/A')} hectares
- Fertilizer Used: {cy.get('fertilizer', 'N/A')} kg
- Pesticide Used: {cy.get('pesticide', 'N/A')} kg""")

        if context.get("crop_recommendation"):
            cr = context["crop_recommendation"]
            context_parts.append(f"""
Crop Recommendation:
- Recommended Crop: {cr.get('prediction', 'N/A')}
- Soil Type: {cr.get('soil_type', 'N/A')}
- NPK Values: N={cr.get('nitrogen', 'N/A')}, P={cr.get('phosphorus', 'N/A')}, K={cr.get('potassium', 'N/A')}
- pH Level: {cr.get('ph_value', 'N/A')}
- Temperature: {cr.get('temperature', 'N/A')}C
- Humidity: {cr.get('humidity', 'N/A')}%
- Rainfall: {cr.get('rainfall', 'N/A')} mm""")

        if context.get("soil_classification"):
            sc = context["soil_classification"]
            context_parts.append(f"""
Soil Classification:
- Detected Soil Type: {sc.get('prediction', 'N/A')}
- Confidence: {sc.get('confidence', 'N/A')}%""")

        if context.get("disease_detection"):
            dd = context["disease_detection"]
            context_parts.append(f"""
Plant Disease Detection:
- Detected Disease: {dd.get('prediction', 'N/A')}
- Confidence: {dd.get('confidence', 'N/A')}%""")

        if context.get("pest_detection"):
            pd = context["pest_detection"]
            pests = pd.get('detections', [])
            pest_list = ", ".join([f"{p.get('pest', 'Unknown')} ({p.get('confidence', 0)}%)" for p in pests]) if pests else "None detected"
            context_parts.append(f"""
Pest Detection:
- Status: {pd.get('prediction', 'N/A')}
- Detected Pests: {pest_list}
- Total Count: {pd.get('total_detections', 0)}""")

        context_text = "\n".join(context_parts) if context_parts else "No prediction data available."

        prompt = f"""You are AgriBot, an expert agricultural AI assistant for the AgriTech AI Platform.
You have access to the following prediction results from machine learning models analyzing the user's farm data:

=== PREDICTION CONTEXT ===
{context_text}
=== END CONTEXT ===

Based on this context, answer the user's question with practical, actionable agricultural advice.
Be specific and reference the prediction data when relevant.
Keep responses concise but helpful (2-4 paragraphs max).
If the user asks about something not covered by the context, provide general agricultural knowledge.

User Question: {user_message}

AgriBot Response:"""
    else:
        # General agricultural assistant without context
        prompt = f"""You are AgriBot, an expert agricultural AI assistant for the AgriTech AI Platform.
You help farmers with questions about crop management, soil health, pest control, disease prevention,
and general farming best practices.

Keep responses concise but helpful (2-4 paragraphs max).
Be practical and actionable in your advice.

User Question: {user_message}

AgriBot Response:"""

    try:
        print(f"[Gemini] Sending request to model gemini-2.5-flash-lite...")
        response = client.models.generate_content(
            model="gemini-2.5-flash-lite",
            contents=prompt
        )
        print(f"[Gemini] Response received: {type(response)}")
        if response and hasattr(response, 'text'):
            print(f"[Gemini] Response text length: {len(response.text)}")
            return response.text
        else:
            print("[Gemini Warning] No text in response")
            return "I couldn't generate a response. Please try again."
    except Exception as e:
        print(f"[Gemini Error] {type(e).__name__}: {str(e)}")
        return f"Sorry, I encountered an error: {str(e)}. Please try again."


def get_quick_suggestions(context: Optional[dict] = None) -> list:
    """
    Generate quick suggestion buttons based on context.
    """
    base_suggestions = [
        "How can I improve my crop yield?",
        "What are the best farming practices for this season?",
        "How do I maintain soil health?"
    ]

    if context:
        suggestions = []

        if context.get("disease_detection"):
            disease = context["disease_detection"].get("prediction", "")
            if disease and "healthy" not in disease.lower():
                suggestions.append(f"How do I treat {disease}?")
                suggestions.append(f"What causes {disease}?")

        if context.get("pest_detection"):
            pest_data = context["pest_detection"]
            if pest_data.get("total_detections", 0) > 0:
                suggestions.append("How do I control these pests organically?")
                suggestions.append("What pesticides are safe for my crop?")

        if context.get("soil_classification"):
            soil = context["soil_classification"].get("prediction", "")
            if soil:
                suggestions.append(f"What crops grow best in {soil}?")
                suggestions.append(f"How do I improve {soil} fertility?")

        if context.get("crop_recommendation"):
            crop = context["crop_recommendation"].get("prediction", "")
            if crop:
                suggestions.append(f"What is the best fertilizer for {crop}?")
                suggestions.append(f"When should I harvest {crop}?")

        return suggestions[:4] if suggestions else base_suggestions[:3]

    return base_suggestions
