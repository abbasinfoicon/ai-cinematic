"""
AI Provider Configuration API
"""

from fastapi import APIRouter
from pydantic import BaseModel
from typing import Optional
import os

router = APIRouter()


class AIConfigResponse(BaseModel):
    story_provider: str
    image_provider: str
    voice_provider: str
    character_provider: str
    providers_available: dict


@router.get("/config", response_model=AIConfigResponse)
async def get_ai_config():
    """Get current AI provider configuration"""
    return AIConfigResponse(
        story_provider=os.getenv("AI_STORY_PROVIDER", "placeholder"),
        image_provider=os.getenv("AI_IMAGE_PROVIDER", "placeholder"),
        voice_provider=os.getenv("AI_VOICE_PROVIDER", "placeholder"),
        character_provider=os.getenv("AI_CHARACTER_PROVIDER", "placeholder"),
        providers_available={
            "story": ["gemini", "openai", "flowise", "placeholder"],
            "image": ["gemini", "openai", "flowise", "placeholder"],
            "voice": ["openai", "flowise", "placeholder"],
            "character": ["gemini", "openai", "flowise", "placeholder"],
        },
    )


@router.get("/status")
async def get_ai_status():
    """Get status of AI providers (API keys configured, etc.)"""
    status = {
        "gemini": {
            "configured": bool(os.getenv("GEMINI_API_KEY")),
            "available": bool(os.getenv("GEMINI_API_KEY")),
        },
        "openai": {
            "configured": bool(os.getenv("OPENAI_API_KEY")),
            "available": bool(os.getenv("OPENAI_API_KEY")),
        },
        "flowise": {
            "configured": bool(os.getenv("FLOWISE_API_URL")),
            "available": bool(os.getenv("FLOWISE_API_URL")),
        },
    }
    return status
