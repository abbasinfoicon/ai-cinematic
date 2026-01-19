"""
OpenAI ChatGPT API integration
"""

import os
import json
from typing import Dict, Optional
import aiohttp

from .base import BaseImageGenerator, BaseVoiceGenerator, BaseStoryGenerator, BaseCharacterGenerator


class OpenAIImageGenerator(BaseImageGenerator):
    """OpenAI DALL-E for image generation"""

    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        self.base_url = "https://api.openai.com/v1/images/generations"

    async def generate_character_image(
        self, character_id: str, name: str, gender: str, age_group: str, role: str, description: Optional[str] = None
    ) -> str:
        """Generate character image using DALL-E"""
        if not self.api_key:
            raise ValueError("OPENAI_API_KEY not set. Please set OPENAI_API_KEY in your .env file to generate realistic character images.")

        # Create a detailed, realistic character portrait prompt
        prompt = f"A realistic, professional portrait photograph of {name}, a {age_group} {gender} {role}. "
        
        # Add age-specific details
        if age_group == "child":
            prompt += "Young child, innocent expression, "
        elif age_group == "teen":
            prompt += "Teenager, youthful appearance, "
        elif age_group == "adult":
            prompt += "Mature adult, professional appearance, "
        elif age_group == "elder":
            prompt += "Elderly person, wise expression, "
        
        # Add role-specific context
        if role:
            role_context = {
                "farmer": "wearing simple work clothes, weathered hands, rural setting",
                "detective": "wearing a suit or trench coat, serious expression, urban setting",
                "wife": "warm expression, everyday clothing, home setting",
                "son": "youthful appearance, casual clothing",
                "protagonist": "confident expression, cinematic lighting",
            }
            prompt += role_context.get(role.lower(), f"as a {role}, ")
        
        if description:
            prompt += f"{description}. "
        
        prompt += "Professional portrait photography, high quality, 8k resolution, detailed facial features, realistic skin texture, natural lighting, cinematic composition, character reference photo, no cartoon or illustration style, photorealistic."

        output_dir = os.path.join(os.getcwd(), "media", "characters")
        os.makedirs(output_dir, exist_ok=True)
        output_path = os.path.join(output_dir, f"{character_id}.jpg")

        async with aiohttp.ClientSession() as session:
            headers = {"Authorization": f"Bearer {self.api_key}"}
            payload = {
                "model": "dall-e-3",
                "prompt": prompt,
                "n": 1,
                "size": "1792x1024",  # Higher resolution (widescreen format)
                "quality": "hd"  # HD quality
            }
            
            async with session.post(self.base_url, json=payload, headers=headers) as response:
                if response.status != 200:
                    error_text = await response.text()
                    raise Exception(f"OpenAI API error: {error_text}")
                
                data = await response.json()
                image_url = data.get("data", [{}])[0].get("url")
                
                if image_url:
                    # Download the image
                    async with session.get(image_url) as img_response:
                        if img_response.status == 200:
                            image_data = await img_response.read()
                            with open(output_path, "wb") as f:
                                f.write(image_data)
                            
                            # Enhance image quality - upscale/resize to 1920x1080 for video
                            try:
                                from PIL import Image
                                img = Image.open(output_path)
                                # Resize to 1920x1080 maintaining aspect ratio, then pad
                                img.thumbnail((1920, 1080), Image.Resampling.LANCZOS)
                                new_img = Image.new("RGB", (1920, 1080), color=(0, 0, 0))
                                new_img.paste(img, ((1920 - img.width) // 2, (1080 - img.height) // 2))
                                new_img.save(output_path, "JPEG", quality=95, optimize=False)
                                print(f"Enhanced image quality to 1920x1080: {output_path}")
                            except Exception as e:
                                print(f"Image enhancement failed (using original): {e}")
                            
                            return output_path
        
        raise Exception("Failed to generate image")


class OpenAIStoryGenerator(BaseStoryGenerator):
    """OpenAI ChatGPT for story generation"""

    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        self.base_url = "https://api.openai.com/v1/chat/completions"

    async def generate_story(
        self, topic: str, genre: str, length: str, additional_context: Optional[str] = None
    ) -> Dict:
        """Generate story using ChatGPT"""
        if not self.api_key:
            raise ValueError("OPENAI_API_KEY not set")

        scene_count = 5 if length == "short" else 10
        
        prompt = f"""Generate a {genre} story about: {topic}

Create {scene_count} scenes with:
- 2-3 main characters (with names, genders, ages, roles)
- Each scene needs: description, visual description, dialogue, camera movement, emotions

Return ONLY valid JSON:
{{
  "title": "Story title",
  "characters": [{{"id": "char_1", "name": "Name", "gender": "male", "ageGroup": "adult", "role": "Role"}}],
  "scenes": [{{"sceneNumber": 1, "description": "...", "visualDescription": "...", "dialogue": [{{"characterId": "char_1", "characterName": "Name", "text": "...", "emotion": "..."}}], "cameraMovement": "zoom"}}]
}}"""

        async with aiohttp.ClientSession() as session:
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
            payload = {
                "model": "gpt-4",
                "messages": [
                    {"role": "system", "content": "You are a professional storyteller. Always return valid JSON only."},
                    {"role": "user", "content": prompt}
                ],
                "temperature": 0.7
            }
            
            async with session.post(self.base_url, json=payload, headers=headers) as response:
                if response.status != 200:
                    error_text = await response.text()
                    raise Exception(f"OpenAI API error: {error_text}")
                
                data = await response.json()
                text = data.get("choices", [{}])[0].get("message", {}).get("content", "")
                
                import re
                json_match = re.search(r'\{.*\}', text, re.DOTALL)
                if json_match:
                    return json.loads(json_match.group())
                raise ValueError("No JSON found in OpenAI response")


class OpenAIVoiceGenerator(BaseVoiceGenerator):
    """OpenAI TTS for voice generation"""

    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        self.base_url = "https://api.openai.com/v1/audio/speech"

    async def generate_voice(
        self, character_id: str, text: str, emotion: Optional[str] = None, voice_type: Optional[str] = None
    ) -> str:
        """Generate voice using OpenAI TTS"""
        if not self.api_key:
            raise ValueError("OPENAI_API_KEY not set")

        # Map voice types to OpenAI voices
        voice_map = {
            "deep_male": "onyx",
            "soft_female": "nova",
            "neutral": "alloy",
        }
        voice = voice_map.get(voice_type or "neutral", "alloy")

        output_dir = os.path.join(os.getcwd(), "media", "audio")
        os.makedirs(output_dir, exist_ok=True)
        output_path = os.path.join(output_dir, f"{character_id}_{hash(text)}.mp3")

        async with aiohttp.ClientSession() as session:
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
            payload = {
                "model": "tts-1-hd",
                "input": text,
                "voice": voice,
                "speed": 1.0
            }
            
            async with session.post(self.base_url, json=payload, headers=headers) as response:
                if response.status != 200:
                    error_text = await response.text()
                    raise Exception(f"OpenAI TTS error: {error_text}")
                
                audio_data = await response.read()
                with open(output_path, "wb") as f:
                    f.write(audio_data)
                
                return output_path


class OpenAICharacterGenerator(BaseCharacterGenerator):
    """OpenAI for character generation"""

    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        self.base_url = "https://api.openai.com/v1/chat/completions"

    async def generate_character(
        self, name: str, role: str, genre: str, description: Optional[str] = None
    ) -> Dict:
        """Generate character details using ChatGPT"""
        if not self.api_key:
            raise ValueError("OPENAI_API_KEY not set")

        prompt = f"""Generate character details for a {genre} story.

Name: {name}
Role: {role}
{f'Description: {description}' if description else ''}

Return JSON:
{{
  "name": "{name}",
  "gender": "male/female/other",
  "ageGroup": "child/teen/adult/elder",
  "role": "{role}",
  "description": "Detailed description",
  "voiceType": "deep_male/soft_female/etc",
  "personality": "Personality traits"
}}"""

        async with aiohttp.ClientSession() as session:
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
            payload = {
                "model": "gpt-4",
                "messages": [
                    {"role": "system", "content": "Return valid JSON only."},
                    {"role": "user", "content": prompt}
                ]
            }
            
            async with session.post(self.base_url, json=payload, headers=headers) as response:
                if response.status != 200:
                    error_text = await response.text()
                    raise Exception(f"OpenAI API error: {error_text}")
                
                data = await response.json()
                text = data.get("choices", [{}])[0].get("message", {}).get("content", "")
                
                import re
                json_match = re.search(r'\{.*\}', text, re.DOTALL)
                if json_match:
                    return json.loads(json_match.group())
                raise ValueError("No JSON found in OpenAI response")
