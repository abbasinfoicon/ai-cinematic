"""
Google Veo Video Generator
Integrates with Google Veo via Gemini API / Vertex AI
Supports text-to-video and image-to-video generation
"""

import os
import base64
import json
from typing import Dict, List, Optional
import aiohttp
from datetime import datetime


class VeoGenerator:
    """
    Google Veo video generation service.
    Uses Gemini API / Vertex AI to generate videos from text or images.
    """

    def __init__(self):
        self.api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
        self.project_id = os.getenv("GCP_PROJECT_ID")
        self.location = os.getenv("GCP_LOCATION", "us-central1")
        
        # Veo model options
        self.models = {
            "veo-2": "veo-2.0-generate-001",
            "veo-3": "veo-3.0-generate-001",
            "veo-3-fast": "veo-3.0-fast-generate-001",
            "veo-3.1": "veo-3.1-generate-001",  # Preview
        }
        
        self.default_model = os.getenv("VEO_MODEL", "veo-3.0-generate-001")
        
        # API endpoints
        self.vertex_ai_base = f"https://{self.location}-aiplatform.googleapis.com/v1"
        self.gemini_api_base = "https://generativelanguage.googleapis.com/v1beta"

    async def text_to_video(
        self,
        prompt: str,
        duration: int = 5,
        resolution: str = "1080p",
        aspect_ratio: str = "16:9",
        model: Optional[str] = None,
        reference_images: Optional[List[str]] = None,
        negative_prompt: Optional[str] = None,
        seed: Optional[int] = None,
        style: str = "cinematic"
    ) -> Dict:
        """
        Generate video from text prompt using Google Veo.
        
        Args:
            prompt: Text description of the video
            duration: Video duration in seconds (5-60)
            resolution: Video resolution (720p, 1080p, 4K)
            aspect_ratio: Aspect ratio (16:9, 9:16, 1:1)
            model: Veo model to use
            reference_images: List of image paths/URLs for style reference
            negative_prompt: What to avoid in the video
            seed: Random seed for reproducibility
            style: Video style (cinematic, realistic, artistic)
            
        Returns:
            Dict with video URL/path and metadata
        """
        if not self.api_key:
            raise ValueError("GEMINI_API_KEY or GOOGLE_API_KEY not set")
        
        model_name = model or self.default_model
        
        # Build request payload
        payload = {
            "prompt": self._enhance_prompt(prompt, style),
            "duration": min(max(duration, 5), 60),  # Clamp between 5-60 seconds
            "resolution": resolution,
            "aspectRatio": aspect_ratio,
            "sampleCount": 1,
        }
        
        if negative_prompt:
            payload["negativePrompt"] = negative_prompt
        
        if seed:
            payload["seed"] = seed
        
        # Add reference images if provided
        if reference_images:
            payload["referenceImages"] = await self._process_reference_images(reference_images)
        
        # Add safety settings
        payload["safetySettings"] = {
            "personGeneration": "allow",  # or "disallow" based on your needs
            "contentFilter": "moderate"
        }
        
        # Call Veo API via Gemini API
        try:
            return await self._call_veo_api(payload, model_name)
        except Exception as e:
            print(f"Veo API error: {e}")
            # Fallback to FFmpeg-based generation
            return await self._fallback_generation(prompt, duration, style)

    async def image_to_video(
        self,
        image_path: str,
        prompt: Optional[str] = None,
        duration: int = 5,
        resolution: str = "1080p",
        aspect_ratio: str = "16:9",
        model: Optional[str] = None
    ) -> Dict:
        """
        Generate video from reference image using Google Veo.
        
        Args:
            image_path: Path to reference image
            prompt: Optional text prompt to guide generation
            duration: Video duration in seconds
            resolution: Video resolution
            aspect_ratio: Aspect ratio
            model: Veo model to use
            
        Returns:
            Dict with video URL/path and metadata
        """
        if not self.api_key:
            raise ValueError("GEMINI_API_KEY or GOOGLE_API_KEY not set")
        
        model_name = model or self.default_model
        
        # Read and encode image
        with open(image_path, "rb") as f:
            image_data = base64.b64encode(f.read()).decode()
        
        payload = {
            "imagePrompt": {
                "imageBytes": image_data
            },
            "duration": min(max(duration, 5), 60),
            "resolution": resolution,
            "aspectRatio": aspect_ratio,
            "sampleCount": 1,
        }
        
        if prompt:
            payload["prompt"] = prompt
        
        try:
            return await self._call_veo_api(payload, model_name)
        except Exception as e:
            print(f"Veo API error: {e}")
            return await self._fallback_generation(prompt or "Video from image", duration)

    async def extend_video(
        self,
        video_path: str,
        prompt: Optional[str] = None,
        duration: int = 5,
        model: Optional[str] = None
    ) -> Dict:
        """
        Extend an existing video using Google Veo.
        
        Args:
            video_path: Path to existing video
            prompt: Optional prompt for extension direction
            duration: Duration of extension
            model: Veo model to use
            
        Returns:
            Dict with extended video URL/path
        """
        if not self.api_key:
            raise ValueError("GEMINI_API_KEY or GOOGLE_API_KEY not set")
        
        model_name = model or self.default_model
        
        # Read and encode video
        with open(video_path, "rb") as f:
            video_data = base64.b64encode(f.read()).decode()
        
        payload = {
            "videoPrompt": {
                "videoBytes": video_data
            },
            "duration": duration,
            "sampleCount": 1,
        }
        
        if prompt:
            payload["prompt"] = prompt
        
        try:
            return await self._call_veo_api(payload, model_name, endpoint="extend")
        except Exception as e:
            print(f"Veo extend error: {e}")
            raise

    async def _call_veo_api(self, payload: Dict, model_name: str, endpoint: str = "generate") -> Dict:
        """Call Google Veo API"""
        # Try Gemini API first (simpler)
        if endpoint == "generate":
            url = f"{self.gemini_api_base}/models/{model_name}:generateVideo"
        else:
            url = f"{self.gemini_api_base}/models/{model_name}:{endpoint}Video"
        
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        async with aiohttp.ClientSession() as session:
            async with session.post(url, json=payload, headers=headers) as response:
                if response.status != 200:
                    error_text = await response.text()
                    raise Exception(f"Veo API error ({response.status}): {error_text}")
                
                data = await response.json()
                
                # Extract video URL or base64
                video_uri = data.get("videoUri") or data.get("videoBase64")
                
                if not video_uri:
                    raise Exception("No video returned from Veo API")
                
                # Download video if it's a URI
                if video_uri.startswith("http"):
                    video_path = await self._download_video(video_uri)
                elif video_uri.startswith("gs://"):
                    # Google Cloud Storage URI
                    video_path = await self._download_from_gcs(video_uri)
                else:
                    # Assume base64
                    video_path = await self._save_base64_video(video_uri)
                
                return {
                    "videoPath": video_path,
                    "videoUrl": f"http://localhost:8000/media/videos/{os.path.basename(video_path)}",
                    "model": model_name,
                    "duration": payload.get("duration"),
                    "resolution": payload.get("resolution"),
                    "createdAt": datetime.now().isoformat()
                }

    async def _process_reference_images(self, image_paths: List[str]) -> List[Dict]:
        """Process reference images for Veo API"""
        processed = []
        
        for img_path in image_paths:
            if os.path.exists(img_path):
                with open(img_path, "rb") as f:
                    image_data = base64.b64encode(f.read()).decode()
                    processed.append({"imageBytes": image_data})
            elif img_path.startswith("http"):
                # Download from URL
                async with aiohttp.ClientSession() as session:
                    async with session.get(img_path) as resp:
                        if resp.status == 200:
                            image_data = base64.b64encode(await resp.read()).decode()
                            processed.append({"imageBytes": image_data})
        
        return processed

    async def _download_video(self, video_url: str) -> str:
        """Download video from URL"""
        output_dir = os.path.join(os.getcwd(), "media", "videos", "veo")
        os.makedirs(output_dir, exist_ok=True)
        
        filename = f"veo_{datetime.now().strftime('%Y%m%d_%H%M%S')}.mp4"
        output_path = os.path.join(output_dir, filename)
        
        async with aiohttp.ClientSession() as session:
            async with session.get(video_url) as response:
                if response.status == 200:
                    with open(output_path, "wb") as f:
                        f.write(await response.read())
                    return output_path
        
        raise Exception(f"Failed to download video from {video_url}")

    async def _download_from_gcs(self, gcs_uri: str) -> str:
        """Download video from Google Cloud Storage"""
        # This would require google-cloud-storage library
        # For now, return error
        raise NotImplementedError("GCS download not implemented. Please use HTTP URLs.")

    async def _save_base64_video(self, base64_data: str) -> str:
        """Save base64-encoded video to file"""
        output_dir = os.path.join(os.getcwd(), "media", "videos", "veo")
        os.makedirs(output_dir, exist_ok=True)
        
        filename = f"veo_{datetime.now().strftime('%Y%m%d_%H%M%S')}.mp4"
        output_path = os.path.join(output_dir, filename)
        
        video_data = base64.b64decode(base64_data)
        with open(output_path, "wb") as f:
            f.write(video_data)
        
        return output_path

    def _enhance_prompt(self, prompt: str, style: str) -> str:
        """Enhance prompt with style-specific keywords"""
        style_keywords = {
            "cinematic": "cinematic, film quality, professional cinematography, dramatic lighting",
            "realistic": "realistic, photorealistic, natural lighting, documentary style",
            "artistic": "artistic, stylized, creative composition, unique visual style",
            "documentary": "documentary style, natural, authentic, real-world setting"
        }
        
        keywords = style_keywords.get(style, style_keywords["cinematic"])
        return f"{prompt}, {keywords}"

    async def _fallback_generation(self, prompt: str, duration: int, style: str = "cinematic") -> Dict:
        """Fallback to FFmpeg-based generation if Veo API fails"""
        print("Falling back to FFmpeg-based video generation...")
        
        from services.image_generator import ImageGenerator
        from utils.ffmpeg import FFmpegProcessor
        
        image_generator = ImageGenerator()
        ffmpeg = FFmpegProcessor()
        
        # Generate image from prompt
        temp_image_path = os.path.join(os.getcwd(), "media", "temp", f"veo_fallback_{hash(prompt)}.jpg")
        os.makedirs(os.path.dirname(temp_image_path), exist_ok=True)
        
        # Use image generator to create image
        char_id = f"temp_{hash(prompt)}"
        image_path = await image_generator.generate_character_image(
            character_id=char_id,
            name="Scene",
            gender="neutral",
            age_group="adult",
            role="Scene",
            description=prompt
        )
        
        # Create video from image
        video_path = await ffmpeg.create_scene_video(
            image_path=image_path,
            camera_movement="zoom",
            duration=duration
        )
        
        return {
            "videoPath": video_path,
            "videoUrl": f"http://localhost:8000/media/videos/{os.path.basename(video_path)}",
            "model": "fallback-ffmpeg",
            "duration": duration,
            "resolution": "1080p",
            "createdAt": datetime.now().isoformat(),
            "note": "Generated using fallback method (FFmpeg)"
        }
