"""
Free Image Generation - Using free APIs for realistic character images
Alternatives to paid OpenAI DALL-E
"""

import os
import aiohttp
from typing import Optional
import json


class FreeImageGenerator:
    """
    Free image generation using various free APIs
    """

    async def generate_character_image(
        self, character_id: str, name: str, gender: str, age_group: str, role: str, description: Optional[str] = None
    ) -> str:
        """
        Generate character image using free APIs.
        Tries multiple free services.
        """
        # Try different free image generation services
        
        # Option 1: Hugging Face Inference API (free tier)
        try:
            return await self._generate_with_huggingface(character_id, name, gender, age_group, role, description)
        except Exception as e:
            print(f"Hugging Face generation failed: {e}")
        
        # Option 2: Replicate (has free tier)
        try:
            return await self._generate_with_replicate(character_id, name, gender, age_group, role, description)
        except Exception as e:
            print(f"Replicate generation failed: {e}")
        
        # If all fail, raise error
        raise Exception("All free image generation services failed. Consider using OpenAI DALL-E or configure Hugging Face/Replicate API keys.")


    async def _generate_with_huggingface(
        self, character_id: str, name: str, gender: str, age_group: str, role: str, description: Optional[str]
    ) -> str:
        """Generate using Hugging Face Inference API (free)"""
        # Hugging Face has free inference API for Stable Diffusion
        api_key = os.getenv("HUGGINGFACE_API_KEY")  # Optional, works without for some models
        
        prompt = f"A realistic, professional portrait photograph of {name}, a {age_group} {gender} {role}. "
        if description:
            prompt += f"{description}. "
        prompt += "Professional photography, high quality, detailed facial features, realistic skin texture, natural lighting, cinematic composition, photorealistic."
        
        # Use a free Stable Diffusion model
        model = "stabilityai/stable-diffusion-2-1"  # Free model
        
        output_dir = os.path.join(os.getcwd(), "media", "characters")
        os.makedirs(output_dir, exist_ok=True)
        output_path = os.path.join(output_dir, f"{character_id}.jpg")
        
        url = f"https://api-inference.huggingface.co/models/{model}"
        headers = {}
        if api_key:
            headers["Authorization"] = f"Bearer {api_key}"
        
        payload = {
            "inputs": prompt,
            "parameters": {
                "num_inference_steps": 50,
                "guidance_scale": 7.5,
            }
        }
        
        async with aiohttp.ClientSession() as session:
            async with session.post(url, json=payload, headers=headers, timeout=aiohttp.ClientTimeout(total=60)) as response:
                if response.status == 200:
                    image_data = await response.read()
                    with open(output_path, "wb") as f:
                        f.write(image_data)
                    return output_path
                else:
                    error_text = await response.text()
                    raise Exception(f"Hugging Face API error: {error_text}")


    async def _generate_with_replicate(
        self, character_id: str, name: str, gender: str, age_group: str, role: str, description: Optional[str]
    ) -> str:
        """Generate using Replicate (has free tier)"""
        api_key = os.getenv("REPLICATE_API_TOKEN")
        if not api_key:
            raise Exception("REPLICATE_API_TOKEN not set")
        
        prompt = f"A realistic, professional portrait photograph of {name}, a {age_group} {gender} {role}. "
        if description:
            prompt += f"{description}. "
        prompt += "Professional photography, high quality, detailed facial features, realistic skin texture, natural lighting, cinematic composition, photorealistic."
        
        output_dir = os.path.join(os.getcwd(), "media", "characters")
        os.makedirs(output_dir, exist_ok=True)
        output_path = os.path.join(output_dir, f"{character_id}.jpg")
        
        # Use a free Stable Diffusion model on Replicate
        url = "https://api.replicate.com/v1/predictions"
        headers = {
            "Authorization": f"Token {api_key}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "version": "stability-ai/stable-diffusion:db21e45d3f7023abc2a46ee38a23973f6dce16bb082a930b0c49861f96d1e5bf",
            "input": {
                "prompt": prompt,
                "num_outputs": 1,
                "image_dimensions": "1024x1024"
            }
        }
        
        async with aiohttp.ClientSession() as session:
            # Create prediction
            async with session.post(url, json=payload, headers=headers) as response:
                if response.status != 201:
                    error_text = await response.text()
                    raise Exception(f"Replicate API error: {error_text}")
                
                prediction = await response.json()
                prediction_url = prediction.get("urls", {}).get("get")
                
                # Poll for result
                import asyncio
                for _ in range(30):  # Wait up to 30 seconds
                    await asyncio.sleep(1)
                    async with session.get(prediction_url, headers=headers) as status_response:
                        status_data = await status_response.json()
                        if status_data.get("status") == "succeeded":
                            output_url = status_data.get("output", [""])[0]
                            # Download image
                            async with session.get(output_url) as img_response:
                                image_data = await img_response.read()
                                with open(output_path, "wb") as f:
                                    f.write(image_data)
                                return output_path
                        elif status_data.get("status") == "failed":
                            raise Exception("Replicate generation failed")
        
        raise Exception("Replicate generation timed out")
