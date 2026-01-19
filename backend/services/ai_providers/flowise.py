"""
Flowise API integration (self-hosted LLM workflows)
"""

import os
import json
from typing import Dict, Optional
import aiohttp

from .base import BaseImageGenerator, BaseVoiceGenerator, BaseStoryGenerator, BaseCharacterGenerator


class FlowiseImageGenerator(BaseImageGenerator):
    """Flowise for image generation"""

    def __init__(self, api_url: Optional[str] = None, api_key: Optional[str] = None):
        self.api_url = api_url or os.getenv("FLOWISE_API_URL", "http://localhost:3000")
        self.api_key = api_key or os.getenv("FLOWISE_API_KEY")

    async def generate_character_image(
        self, character_id: str, name: str, gender: str, age_group: str, role: str, description: Optional[str] = None
    ) -> str:
        """Generate character image using Flowise workflow"""
        if not self.api_url:
            raise ValueError("FLOWISE_API_URL not set")

        prompt = f"A cinematic portrait of {name}, a {age_group} {gender} {role}. "
        if description:
            prompt += description
        prompt += " Professional photography, high quality, detailed, cinematic lighting."

        # Flowise endpoint for image generation workflow
        endpoint = f"{self.api_url}/api/v1/prediction/{os.getenv('FLOWISE_IMAGE_WORKFLOW_ID', 'image-generation')}"
        
        output_dir = os.path.join(os.getcwd(), "media", "characters")
        os.makedirs(output_dir, exist_ok=True)
        output_path = os.path.join(output_dir, f"{character_id}.jpg")

        async with aiohttp.ClientSession() as session:
            headers = {"Content-Type": "application/json"}
            if self.api_key:
                headers["Authorization"] = f"Bearer {self.api_key}"
            
            payload = {
                "question": prompt,
                "overrideConfig": {}
            }
            
            async with session.post(endpoint, json=payload, headers=headers) as response:
                if response.status != 200:
                    error_text = await response.text()
                    raise Exception(f"Flowise API error: {error_text}")
                
                data = await response.json()
                # Flowise returns different formats, adjust based on your workflow
                image_url = data.get("imageUrl") or data.get("output", {}).get("imageUrl")
                
                if image_url:
                    async with session.get(image_url) as img_response:
                        if img_response.status == 200:
                            image_data = await img_response.read()
                            with open(output_path, "wb") as f:
                                f.write(image_data)
                            return output_path
        
        raise Exception("Failed to generate image")


class FlowiseStoryGenerator(BaseStoryGenerator):
    """Flowise for story generation"""

    def __init__(self, api_url: Optional[str] = None, api_key: Optional[str] = None):
        self.api_url = api_url or os.getenv("FLOWISE_API_URL", "http://localhost:3000")
        self.api_key = api_key or os.getenv("FLOWISE_API_KEY")

    async def generate_story(
        self, topic: str, genre: str, length: str, additional_context: Optional[str] = None
    ) -> Dict:
        """Generate story using Flowise workflow"""
        if not self.api_url:
            raise ValueError("FLOWISE_API_URL not set")

        scene_count = 5 if length == "short" else 10
        
        prompt = f"""Generate a {genre} story about: {topic}

Create {scene_count} scenes with characters, dialogue, and visual descriptions.
Return valid JSON with title, characters array, and scenes array."""

        endpoint = f"{self.api_url}/api/v1/prediction/{os.getenv('FLOWISE_STORY_WORKFLOW_ID', 'story-generation')}"

        async with aiohttp.ClientSession() as session:
            headers = {"Content-Type": "application/json"}
            if self.api_key:
                headers["Authorization"] = f"Bearer {self.api_key}"
            
            payload = {
                "question": prompt,
                "overrideConfig": {}
            }
            
            async with session.post(endpoint, json=payload, headers=headers) as response:
                if response.status != 200:
                    error_text = await response.text()
                    raise Exception(f"Flowise API error: {error_text}")
                
                data = await response.json()
                text = data.get("text") or data.get("output", {}).get("text", "")
                
                import re
                json_match = re.search(r'\{.*\}', text, re.DOTALL)
                if json_match:
                    return json.loads(json_match.group())
                raise ValueError("No JSON found in Flowise response")


class FlowiseVoiceGenerator(BaseVoiceGenerator):
    """Flowise for voice generation"""

    def __init__(self, api_url: Optional[str] = None, api_key: Optional[str] = None):
        self.api_url = api_url or os.getenv("FLOWISE_API_URL", "http://localhost:3000")
        self.api_key = api_key or os.getenv("FLOWISE_API_KEY")

    async def generate_voice(
        self, character_id: str, text: str, emotion: Optional[str] = None, voice_type: Optional[str] = None
    ) -> str:
        """Generate voice using Flowise TTS workflow"""
        if not self.api_url:
            raise ValueError("FLOWISE_API_URL not set")

        endpoint = f"{self.api_url}/api/v1/prediction/{os.getenv('FLOWISE_VOICE_WORKFLOW_ID', 'voice-generation')}"
        
        output_dir = os.path.join(os.getcwd(), "media", "audio")
        os.makedirs(output_dir, exist_ok=True)
        output_path = os.path.join(output_dir, f"{character_id}_{hash(text)}.wav")

        async with aiohttp.ClientSession() as session:
            headers = {"Content-Type": "application/json"}
            if self.api_key:
                headers["Authorization"] = f"Bearer {self.api_key}"
            
            payload = {
                "question": f"Generate voice for: {text}",
                "overrideConfig": {
                    "voiceType": voice_type or "neutral",
                    "emotion": emotion or "neutral"
                }
            }
            
            async with session.post(endpoint, json=payload, headers=headers) as response:
                if response.status != 200:
                    error_text = await response.text()
                    raise Exception(f"Flowise API error: {error_text}")
                
                data = await response.json()
                audio_url = data.get("audioUrl") or data.get("output", {}).get("audioUrl")
                
                if audio_url:
                    async with session.get(audio_url) as audio_response:
                        if audio_response.status == 200:
                            audio_data = await audio_response.read()
                            with open(output_path, "wb") as f:
                                f.write(audio_data)
                            return output_path
        
        raise Exception("Failed to generate voice")


class FlowiseCharacterGenerator(BaseCharacterGenerator):
    """Flowise for character generation"""

    def __init__(self, api_url: Optional[str] = None, api_key: Optional[str] = None):
        self.api_url = api_url or os.getenv("FLOWISE_API_URL", "http://localhost:3000")
        self.api_key = api_key or os.getenv("FLOWISE_API_KEY")

    async def generate_character(
        self, name: str, role: str, genre: str, description: Optional[str] = None
    ) -> Dict:
        """Generate character using Flowise workflow"""
        if not self.api_url:
            raise ValueError("FLOWISE_API_URL not set")

        prompt = f"Generate character details for {name}, a {role} in a {genre} story."

        endpoint = f"{self.api_url}/api/v1/prediction/{os.getenv('FLOWISE_CHARACTER_WORKFLOW_ID', 'character-generation')}"

        async with aiohttp.ClientSession() as session:
            headers = {"Content-Type": "application/json"}
            if self.api_key:
                headers["Authorization"] = f"Bearer {self.api_key}"
            
            payload = {
                "question": prompt,
                "overrideConfig": {}
            }
            
            async with session.post(endpoint, json=payload, headers=headers) as response:
                if response.status != 200:
                    error_text = await response.text()
                    raise Exception(f"Flowise API error: {error_text}")
                
                data = await response.json()
                text = data.get("text") or data.get("output", {}).get("text", "")
                
                import re
                json_match = re.search(r'\{.*\}', text, re.DOTALL)
                if json_match:
                    return json.loads(json_match.group())
                raise ValueError("No JSON found in Flowise response")
