"""
Google Gemini API integration
"""

import os
import json
from typing import Dict, Optional
import aiohttp

from .base import BaseImageGenerator, BaseVoiceGenerator, BaseStoryGenerator, BaseCharacterGenerator


class GeminiImageGenerator(BaseImageGenerator):
    """Gemini for image generation (via Imagen or image generation API)"""

    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv("GEMINI_API_KEY")
        self.base_url = "https://generativelanguage.googleapis.com/v1beta"

    async def generate_character_image(
        self, character_id: str, name: str, gender: str, age_group: str, role: str, description: Optional[str] = None
    ) -> str:
        """Generate character image using Gemini/Imagen"""
        if not self.api_key:
            raise ValueError("GEMINI_API_KEY not set")

        prompt = f"A cinematic portrait of {name}, a {age_group} {gender} {role}. "
        if description:
            prompt += description
        prompt += " Professional photography, high quality, detailed, cinematic lighting."

        # Note: Gemini doesn't directly generate images, but can be used with Imagen API
        # For now, return placeholder - implement Imagen API integration
        raise NotImplementedError("Gemini image generation via Imagen API not yet implemented")


class GeminiStoryGenerator(BaseStoryGenerator):
    """Gemini for story generation"""

    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv("GEMINI_API_KEY")
        # Use gemini-1.5-flash (faster) or gemini-1.5-pro (better quality)
        self.model = os.getenv("GEMINI_MODEL", "gemini-1.5-flash")
        self.base_url = f"https://generativelanguage.googleapis.com/v1beta/models/{self.model}:generateContent"

    async def generate_story(
        self, topic: str, genre: str, length: str, additional_context: Optional[str] = None
    ) -> Dict:
        """Generate story using Gemini"""
        if not self.api_key:
            raise ValueError("GEMINI_API_KEY not set")

        scene_count = 5 if length == "short" else 10
        
        prompt = f"""Generate a {genre} story about: {topic}

Requirements:
- Create {scene_count} scenes
- Include 2-3 main characters with names, genders, ages, and roles
- Each scene should have:
  - A description
  - Visual description for cinematic video
  - Dialogue between characters
  - Camera movement (zoom, pan, static, or fade)
  - Emotion for dialogue

Return the response as a JSON object with this structure:
{{
  "title": "Story title",
  "characters": [
    {{"id": "char_1", "name": "Name", "gender": "male/female", "ageGroup": "adult", "role": "Role"}},
    ...
  ],
  "scenes": [
    {{
      "sceneNumber": 1,
      "description": "Scene description",
      "visualDescription": "Visual description for video",
      "dialogue": [
        {{"characterId": "char_1", "characterName": "Name", "text": "Dialogue text", "emotion": "emotion"}}
      ],
      "cameraMovement": "zoom/pan/static/fade"
    }},
    ...
  ]
}}

Make sure the story is {genre} themed and engaging."""

        async with aiohttp.ClientSession() as session:
            url = f"{self.base_url}?key={self.api_key}"
            payload = {
                "contents": [{
                    "parts": [{"text": prompt}]
                }]
            }
            
            async with session.post(url, json=payload) as response:
                if response.status != 200:
                    error_text = await response.text()
                    raise Exception(f"Gemini API error: {error_text}")
                
                data = await response.json()
                text = data.get("candidates", [{}])[0].get("content", {}).get("parts", [{}])[0].get("text", "")
                
                # Extract JSON from response
                try:
                    # Try to find JSON in the response
                    import re
                    json_match = re.search(r'\{.*\}', text, re.DOTALL)
                    if json_match:
                        story_data = json.loads(json_match.group())
                        return story_data
                    else:
                        raise ValueError("No JSON found in Gemini response")
                except json.JSONDecodeError as e:
                    raise ValueError(f"Failed to parse Gemini response as JSON: {e}")


class GeminiCharacterGenerator(BaseCharacterGenerator):
    """Gemini for character generation"""

    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv("GEMINI_API_KEY")
        # Use gemini-1.5-flash (faster) or gemini-1.5-pro (better quality)
        self.model = os.getenv("GEMINI_MODEL", "gemini-1.5-flash")
        self.base_url = f"https://generativelanguage.googleapis.com/v1beta/models/{self.model}:generateContent"

    async def generate_character(
        self, name: str, role: str, genre: str, description: Optional[str] = None
    ) -> Dict:
        """Generate character details using Gemini"""
        if not self.api_key:
            raise ValueError("GEMINI_API_KEY not set")

        prompt = f"""Generate detailed character information for a {genre} story.

Character: {name}
Role: {role}
{f'Description: {description}' if description else ''}

Return JSON:
{{
  "name": "{name}",
  "gender": "male/female/other",
  "ageGroup": "child/teen/adult/elder",
  "role": "{role}",
  "description": "Detailed character description",
  "voiceType": "deep_male/soft_female/etc",
  "personality": "Character personality traits"
}}"""

        async with aiohttp.ClientSession() as session:
            url = f"{self.base_url}?key={self.api_key}"
            payload = {
                "contents": [{
                    "parts": [{"text": prompt}]
                }]
            }
            
            async with session.post(url, json=payload) as response:
                if response.status != 200:
                    error_text = await response.text()
                    raise Exception(f"Gemini API error: {error_text}")
                
                data = await response.json()
                text = data.get("candidates", [{}])[0].get("content", {}).get("parts", [{}])[0].get("text", "")
                
                import re
                json_match = re.search(r'\{.*\}', text, re.DOTALL)
                if json_match:
                    return json.loads(json_match.group())
                raise ValueError("No JSON found in Gemini response")
