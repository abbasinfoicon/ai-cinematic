"""
Factory for creating AI provider instances
"""

import os
from typing import Optional
from .base import BaseImageGenerator, BaseVoiceGenerator, BaseStoryGenerator, BaseCharacterGenerator
from .gemini import GeminiImageGenerator, GeminiStoryGenerator, GeminiCharacterGenerator
from .openai import (
    OpenAIImageGenerator,
    OpenAIStoryGenerator,
    OpenAIVoiceGenerator,
    OpenAICharacterGenerator,
)
from .flowise import (
    FlowiseImageGenerator,
    FlowiseStoryGenerator,
    FlowiseVoiceGenerator,
    FlowiseCharacterGenerator,
)


class AIProviderFactory:
    """Factory for creating AI provider instances"""

    @staticmethod
    def get_image_generator(provider: Optional[str] = None) -> BaseImageGenerator:
        """Get image generator for specified provider"""
        provider = provider or os.getenv("AI_IMAGE_PROVIDER", "free").lower()

        # Default to free (ImageGenerator will use free options)
        if provider == "placeholder" or provider == "free" or not provider:
            from services.image_generator import ImageGenerator
            return ImageGenerator()  # Uses free image generation by default
        
        if provider == "gemini":
            return GeminiImageGenerator()
        elif provider == "openai" or provider == "chatgpt":
            return OpenAIImageGenerator()
        elif provider == "flowise" or provider == "flow":
            return FlowiseImageGenerator()
        else:
            # Default to free
            from services.image_generator import ImageGenerator
            return ImageGenerator()

    @staticmethod
    def get_voice_generator(provider: Optional[str] = None) -> BaseVoiceGenerator:
        """Get voice generator for specified provider"""
        provider = provider or os.getenv("AI_VOICE_PROVIDER", "free").lower()

        # Default to free TTS (no API keys needed)
        if provider == "placeholder" or provider == "free" or not provider:
            from services.voice_engine import VoiceEngine
            return VoiceEngine()  # VoiceEngine now uses free TTS by default
        
        if provider == "openai" or provider == "chatgpt":
            # Only return OpenAI if explicitly requested
            return OpenAIVoiceGenerator()
        elif provider == "flowise" or provider == "flow":
            return FlowiseVoiceGenerator()
        else:
            # Default to free TTS
            from services.voice_engine import VoiceEngine
            return VoiceEngine()

    @staticmethod
    def get_story_generator(provider: Optional[str] = None) -> BaseStoryGenerator:
        """Get story generator for specified provider"""
        provider = provider or os.getenv("AI_STORY_PROVIDER", "placeholder").lower()

        if provider == "gemini":
            return GeminiStoryGenerator()
        elif provider == "openai" or provider == "chatgpt":
            return OpenAIStoryGenerator()
        elif provider == "flowise" or provider == "flow":
            return FlowiseStoryGenerator()
        else:
            # Return placeholder generator
            from services.story_engine import StoryEngine
            return StoryEngine()

    @staticmethod
    def get_character_generator(provider: Optional[str] = None) -> BaseCharacterGenerator:
        """Get character generator for specified provider"""
        provider = provider or os.getenv("AI_CHARACTER_PROVIDER", "placeholder").lower()

        if provider == "gemini":
            return GeminiCharacterGenerator()
        elif provider == "openai" or provider == "chatgpt":
            return OpenAICharacterGenerator()
        elif provider == "flowise" or provider == "flow":
            return FlowiseCharacterGenerator()
        else:
            # Return None - use default character creation
            return None
