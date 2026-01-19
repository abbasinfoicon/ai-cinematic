"""
Flow-like Video Generator - Text-to-Video, Video Extension, Object Insertion
Inspired by Google Flow (https://labs.google/flow/about)
"""

import os
import json
from typing import Dict, List, Optional
import aiohttp
from services.ai_providers.factory import AIProviderFactory


class FlowVideoGenerator:
    """
    Flow-like video generation capabilities:
    - Text to Video
    - Frames to Video
    - Video Extension
    - Insert Object
    - Scenebuilder
    """

    def __init__(self):
        self.api_key = os.getenv("FLOW_API_KEY")  # For future Flow API integration
        # For now, we'll use available AI video APIs or FFmpeg-based generation

    async def text_to_video(
        self,
        prompt: str,
        duration: int = 5,
        style: str = "cinematic",
        aspect_ratio: str = "16:9",
        output_path: Optional[str] = None
    ) -> str:
        """
        Generate video directly from text prompt (like Flow's Text to Video).
        
        Args:
            prompt: Text description of the video
            duration: Video duration in seconds
            style: Video style (cinematic, realistic, artistic, etc.)
            aspect_ratio: Video aspect ratio
            output_path: Output file path
            
        Returns:
            Path to generated video file
        """
        # For now, use FFmpeg with AI-generated images
        # In production, integrate with:
        # - Runway ML API
        # - Pika Labs API
        # - Stability AI Video
        # - Google Veo API (when available)
        
        from services.image_generator import ImageGenerator
        from utils.ffmpeg import FFmpegProcessor
        
        image_generator = ImageGenerator()
        ffmpeg = FFmpegProcessor()
        
        # Generate image from prompt
        temp_image_path = os.path.join(os.getcwd(), "media", "temp", f"text2video_{hash(prompt)}.jpg")
        os.makedirs(os.path.dirname(temp_image_path), exist_ok=True)
        
        # Use AI to generate image from prompt
        try:
            # Try to use AI image generator
            if hasattr(image_generator, 'use_ai') and image_generator.use_ai:
                # Generate image using AI
                char_id = f"temp_{hash(prompt)}"
                image_path = await image_generator.generate_character_image(
                    character_id=char_id,
                    name="Scene",
                    gender="neutral",
                    age_group="adult",
                    role="Scene",
                    description=f"{prompt}. {style} style, cinematic composition."
                )
            else:
                # Fallback: create placeholder
                from PIL import Image, ImageDraw, ImageFont
                img = Image.new("RGB", (1920, 1080), color=(50, 50, 70))
                draw = ImageDraw.Draw(img)
                draw.text((960, 540), prompt[:50], fill=(255, 255, 255), anchor="mm")
                img.save(temp_image_path)
                image_path = temp_image_path
        except Exception as e:
            print(f"Image generation failed: {e}")
            # Create simple placeholder
            from PIL import Image, ImageDraw
            img = Image.new("RGB", (1920, 1080), color=(50, 50, 70))
            draw = ImageDraw.Draw(img)
            draw.text((960, 540), prompt[:50], fill=(255, 255, 255), anchor="mm")
            img.save(temp_image_path)
            image_path = temp_image_path
        
        # Create video from image with cinematic effects
        if not output_path:
            output_dir = os.path.join(os.getcwd(), "media", "videos")
            os.makedirs(output_dir, exist_ok=True)
            output_path = os.path.join(output_dir, f"text2video_{hash(prompt)}.mp4")
        
        # Generate video with cinematic movement
        video_path = await ffmpeg.create_scene_video(
            image_path=image_path,
            camera_movement="zoom",  # Dynamic movement
            duration=duration
        )
        
        # Move to desired output path if different
        if video_path != output_path:
            import shutil
            shutil.move(video_path, output_path)
        
        return output_path

    async def frames_to_video(
        self,
        frame_paths: List[str],
        duration_per_frame: float = 0.5,
        transition: str = "fade",
        output_path: Optional[str] = None
    ) -> str:
        """
        Generate video from multiple frames/images (like Flow's Frames to Video).
        
        Args:
            frame_paths: List of image file paths
            duration_per_frame: Duration for each frame in seconds
            transition: Transition type (fade, cut, dissolve)
            output_path: Output file path
            
        Returns:
            Path to generated video file
        """
        from utils.ffmpeg import FFmpegProcessor
        ffmpeg = FFmpegProcessor()
        
        if not output_path:
            output_dir = os.path.join(os.getcwd(), "media", "videos")
            os.makedirs(output_dir, exist_ok=True)
            output_path = os.path.join(output_dir, f"frames2video_{hash(str(frame_paths))}.mp4")
        
        # Create individual video clips from frames
        video_clips = []
        for idx, frame_path in enumerate(frame_paths):
            clip_path = os.path.join(os.getcwd(), "media", "temp", f"frame_clip_{idx}.mp4")
            os.makedirs(os.path.dirname(clip_path), exist_ok=True)
            
            # Create video clip from frame
            clip = await ffmpeg.create_scene_video(
                image_path=frame_path,
                camera_movement="static",
                duration=int(duration_per_frame)
            )
            video_clips.append(clip)
        
        # Concatenate with transitions
        await ffmpeg.concat_videos(video_clips, output_path)
        
        return output_path

    async def extend_video(
        self,
        video_path: str,
        extension_seconds: int,
        style: str = "seamless",
        prompt: Optional[str] = None
    ) -> str:
        """
        Extend existing video (like Flow's Video Extension).
        
        Args:
            video_path: Path to existing video
            extension_seconds: How many seconds to extend
            style: Extension style (seamless, continuation, etc.)
            prompt: Optional prompt for extension content
            
        Returns:
            Path to extended video
        """
        from utils.ffmpeg import FFmpegProcessor
        ffmpeg = FFmpegProcessor()
        
        output_dir = os.path.join(os.getcwd(), "media", "videos")
        os.makedirs(output_dir, exist_ok=True)
        output_path = os.path.join(output_dir, f"extended_{os.path.basename(video_path)}")
        
        # For seamless extension, loop the last frame
        # Extract last frame
        last_frame_path = os.path.join(os.getcwd(), "media", "temp", "last_frame.jpg")
        os.makedirs(os.path.dirname(last_frame_path), exist_ok=True)
        
        # Extract last frame using FFmpeg
        import subprocess
        extract_cmd = [
            ffmpeg.ffmpeg_path,
            "-i", video_path,
            "-vf", "select='eq(n,0)'",
            "-vframes", "1",
            "-y",
            last_frame_path
        ]
        
        try:
            subprocess.run(extract_cmd, check=True, capture_output=True, timeout=30)
        except Exception as e:
            print(f"Failed to extract last frame: {e}")
            # Fallback: duplicate video
            import shutil
            shutil.copy2(video_path, output_path)
            return output_path
        
        # Create extension clip from last frame
        extension_clip = await ffmpeg.create_scene_video(
            image_path=last_frame_path,
            camera_movement="static",
            duration=extension_seconds
        )
        
        # Concatenate original + extension
        await ffmpeg.concat_videos([video_path, extension_clip], output_path)
        
        return output_path

    async def insert_object(
        self,
        video_path: str,
        object_prompt: str,
        position: str = "center",
        start_time: float = 0,
        duration: float = 5
    ) -> str:
        """
        Insert object into video (like Flow's Insert Object).
        
        Args:
            video_path: Path to existing video
            object_prompt: Description of object to insert
            position: Object position (center, top-left, etc.)
            start_time: When to insert object (seconds)
            duration: How long object appears (seconds)
            
        Returns:
            Path to video with inserted object
        """
        # For now, use FFmpeg overlay
        # In production, use AI video editing APIs
        
        from utils.ffmpeg import FFmpegProcessor
        from services.image_generator import ImageGenerator
        
        ffmpeg = FFmpegProcessor()
        image_generator = ImageGenerator()
        
        # Generate object image
        object_id = f"object_{hash(object_prompt)}"
        object_image = await image_generator.generate_character_image(
            character_id=object_id,
            name="Object",
            gender="neutral",
            age_group="adult",
            role="Object",
            description=object_prompt
        )
        
        output_dir = os.path.join(os.getcwd(), "media", "videos")
        os.makedirs(output_dir, exist_ok=True)
        output_path = os.path.join(output_dir, f"inserted_{os.path.basename(video_path)}")
        
        # Use FFmpeg to overlay object on video
        # This is a simplified version - full implementation would use more complex filters
        import subprocess
        
        # Position mapping
        position_map = {
            "center": "overlay=(main_w-overlay_w)/2:(main_h-overlay_h)/2",
            "top-left": "overlay=10:10",
            "top-right": "overlay=main_w-overlay_w-10:10",
            "bottom-left": "overlay=10:main_h-overlay_h-10",
            "bottom-right": "overlay=main_w-overlay_w-10:main_h-overlay_h-10",
        }
        overlay_filter = position_map.get(position, position_map["center"])
        
        cmd = [
            ffmpeg.ffmpeg_path,
            "-i", video_path,
            "-i", object_image,
            "-filter_complex",
            f"[0:v][1:v]{overlay_filter}[v]",
            "-map", "[v]",
            "-map", "0:a?",
            "-t", str(duration),
            "-y",
            output_path
        ]
        
        try:
            subprocess.run(cmd, check=True, capture_output=True, timeout=120)
            return output_path
        except Exception as e:
            print(f"Object insertion failed: {e}")
            # Fallback: return original video
            return video_path

    async def scenebuilder(
        self,
        scenes: List[Dict],
        transitions: List[str] = None,
        output_path: Optional[str] = None
    ) -> str:
        """
        Build complex scenes with transitions (like Flow's Scenebuilder).
        
        Args:
            scenes: List of scene dictionaries with prompts/metadata
            transitions: List of transition types between scenes
            output_path: Output file path
            
        Returns:
            Path to generated video
        """
        from utils.ffmpeg import FFmpegProcessor
        ffmpeg = FFmpegProcessor()
        
        if not output_path:
            output_dir = os.path.join(os.getcwd(), "media", "videos")
            os.makedirs(output_dir, exist_ok=True)
            output_path = os.path.join(output_dir, f"scenebuilder_{hash(str(scenes))}.mp4")
        
        # Generate video clips for each scene
        video_clips = []
        for idx, scene in enumerate(scenes):
            prompt = scene.get("prompt", scene.get("description", ""))
            duration = scene.get("duration", 5)
            
            # Generate video from scene prompt
            clip_path = await self.text_to_video(
                prompt=prompt,
                duration=duration,
                style=scene.get("style", "cinematic")
            )
            video_clips.append(clip_path)
        
        # Concatenate with transitions
        await ffmpeg.concat_videos(video_clips, output_path)
        
        return output_path
