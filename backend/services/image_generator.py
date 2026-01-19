"""
Image Generation Service
Generates character images using AI (Stable Diffusion placeholder).
In production, integrate with local Stable Diffusion or other free image generation.
"""

import os
from PIL import Image, ImageDraw, ImageFont
import random
from typing import Optional
from services.ai_providers.base import BaseImageGenerator


class ImageGenerator(BaseImageGenerator):
    """
    Generates character reference images.
    Uses placeholder generation for now, can be extended to use Stable Diffusion.
    """

    def __init__(self):
        self.output_dir = os.path.join(os.getcwd(), "media", "characters")
        os.makedirs(self.output_dir, exist_ok=True)
        
        # Lazy initialization flags - will be initialized when needed
        self._free_image_generator = None
        self._ai_provider = None
        self._use_free_ai = None
        self._use_ai = None
        
        print("Image generator: Initialized (will use free/paid options when generating)")

    async def generate_character_image(
        self,
        character_id: str,
        name: str,
        gender: str = "male",
        age_group: str = "adult",
        role: str = "",
        description: str = None,
    ) -> str:
        """
        Generate a character reference image.
        Returns path to generated image file.
        """
        # Initialize providers if not already done
        self._initialize_providers()
        
        # Priority 1: Try FREE image generation (no API keys needed for Hugging Face)
        if self._use_free_ai and self._free_image_generator:
            try:
                print(f"Generating realistic character image using FREE AI for {name} ({character_id})")
                result = await self._free_image_generator.generate_character_image(
                    character_id, name, gender, age_group, role, description
                )
                if result and os.path.exists(result):
                    print(f"✅ Successfully generated realistic FREE character image: {result}")
                    return result
            except Exception as e:
                print(f"Free image generation failed: {e}")
                print("Trying paid provider...")
        
        # Priority 2: Try paid AI provider if configured
        if self._use_ai and self._ai_provider:
            try:
                print(f"Generating realistic character image using PAID AI for {name} ({character_id})")
                result = await self._ai_provider.generate_character_image(
                    character_id, name, gender, age_group, role, description
                )
                if result and os.path.exists(result):
                    print(f"✅ Successfully generated realistic PAID character image: {result}")
                    return result
            except Exception as e:
                print(f"Paid AI image generation failed: {e}")

        # Priority 3: Fallback to placeholder (last resort)
        print(f"⚠️ WARNING: Using placeholder image for {name}.")
        print("   To get realistic images:")
        print("   1. FREE: Hugging Face works automatically (no API key needed)")
        print("   2. PAID: Set AI_IMAGE_PROVIDER=openai and OPENAI_API_KEY in .env")
        output_path = os.path.join(self.output_dir, f"{character_id}.jpg")
        await self._create_placeholder_image(
            output_path, name, gender, age_group, role
        )
        return output_path

    async def _create_placeholder_image(
        self, output_path: str, name: str, gender: str, age_group: str, role: str
    ):
        """Create a placeholder image with character information"""
        # Create a 1920x1080 image
        width, height = 1920, 1080
        img = Image.new("RGB", (width, height), color=(40, 40, 50))

        draw = ImageDraw.Draw(img)

        # Try to use a font, fallback to default if not available
        try:
            # Try to use a larger font
            font_large = ImageFont.truetype("arial.ttf", 80)
            font_medium = ImageFont.truetype("arial.ttf", 50)
            font_small = ImageFont.truetype("arial.ttf", 40)
        except:
            font_large = ImageFont.load_default()
            font_medium = ImageFont.load_default()
            font_small = ImageFont.load_default()

        # Draw character information
        y_offset = height // 3
        text_color = (255, 255, 255)

        # Character name
        draw.text(
            (width // 2, y_offset),
            name,
            fill=text_color,
            font=font_large,
            anchor="mm",
        )

        # Role
        if role:
            draw.text(
                (width // 2, y_offset + 100),
                role,
                fill=(200, 200, 200),
                font=font_medium,
                anchor="mm",
            )

        # Character details
        details = f"{gender.title()} • {age_group.title()}"
        draw.text(
            (width // 2, y_offset + 180),
            details,
            fill=(180, 180, 180),
            font=font_small,
            anchor="mm",
        )

        # Draw a simple character silhouette or icon
        center_x, center_y = width // 2, height // 2 + 100
        # Draw a simple circle for head
        head_radius = 80
        draw.ellipse(
            [
                center_x - head_radius,
                center_y - head_radius - 50,
                center_x + head_radius,
                center_y - head_radius + 50,
            ],
            fill=(100, 100, 120),
            outline=(150, 150, 170),
            width=3,
        )

        # Draw body (rectangle)
        body_width, body_height = 120, 200
        draw.rectangle(
            [
                center_x - body_width // 2,
                center_y - 50,
                center_x + body_width // 2,
                center_y - 50 + body_height,
            ],
            fill=(80, 80, 100),
            outline=(130, 130, 150),
            width=3,
        )

        # Save image with high quality
        img.save(output_path, "JPEG", quality=95, optimize=False)
        print(f"Generated placeholder character image: {output_path}")

    async def generate_with_stable_diffusion(
        self, prompt: str, output_path: str
    ) -> str:
        """
        Placeholder for Stable Diffusion integration.
        In production, use:
        - Stable Diffusion WebUI API
        - diffusers library
        - Other free image generation tools
        """
        # Example integration:
        # from diffusers import StableDiffusionPipeline
        # pipe = StableDiffusionPipeline.from_pretrained("runwayml/stable-diffusion-v1-5")
        # image = pipe(prompt).images[0]
        # image.save(output_path)
        pass
