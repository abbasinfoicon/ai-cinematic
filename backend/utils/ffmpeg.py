"""
FFmpeg utilities for video processing
Handles image-to-video conversion, effects, and final rendering.
"""

import os
import subprocess
from typing import List, Optional


class FFmpegProcessor:
    """
    FFmpeg wrapper for video processing.
    Creates cinematic effects: zoom, pan, lighting, color grading.
    """

    def __init__(self):
        self.ffmpeg_path = self._find_ffmpeg()
        if not self._verify_ffmpeg():
            raise RuntimeError(
                f"FFmpeg not found or not working. Please install FFmpeg and ensure it's in your PATH. "
                f"Tried: {self.ffmpeg_path}"
            )
    
    def _verify_ffmpeg(self) -> bool:
        """Verify FFmpeg is working"""
        try:
            result = subprocess.run(
                [self.ffmpeg_path, "-version"],
                capture_output=True,
                timeout=5
            )
            return result.returncode == 0
        except Exception as e:
            print(f"FFmpeg verification failed: {e}")
            return False

    def _find_ffmpeg(self) -> str:
        """Find FFmpeg executable"""
        # Try common paths
        paths = ["ffmpeg", "/usr/bin/ffmpeg", "C:\\ffmpeg\\bin\\ffmpeg.exe"]
        for path in paths:
            try:
                subprocess.run([path, "-version"], capture_output=True, check=True)
                return path
            except (subprocess.CalledProcessError, FileNotFoundError):
                continue
        return "ffmpeg"  # Fallback to PATH

    async def create_scene_video(
        self, image_path: str, camera_movement: str = "static", duration: int = 5
    ) -> str:
        """
        Create a video clip from a reference image with cinematic effects.
        NO image regeneration - uses the same image throughout.
        """
        # Ensure output directory exists
        output_dir = os.path.join(os.getcwd(), "media", "videos")
        os.makedirs(output_dir, exist_ok=True)
        
        # Use absolute path for output
        output_filename = f"scene_{abs(hash(image_path))}.mp4"
        output_path = os.path.join(output_dir, output_filename)

        # Base filter for image to video
        base_filter = "scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2"

        # Add camera movement effects (SAME-FRAME animation only - no regeneration)
        # Flow-style: Slow camera push, pan, lighting changes, color grading
        if camera_movement == "zoom" or camera_movement == "push":
            # Slow camera push (zoom in gradually)
            filter_complex = f"{base_filter},zoompan=z='min(zoom+0.001,1.3)':d={duration * 25}:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)'"
        elif camera_movement == "pan":
            # Smooth pan effect
            filter_complex = f"{base_filter},crop=1920:1080:'if(gte(t,0), (iw-ow)/2 + (iw-ow)*t/{duration}, (iw-ow)/2)':ih/2"
        elif camera_movement == "fade":
            # Fade in/out with lighting change
            filter_complex = f"{base_filter},fade=t=in:st=0:d=1,fade=t=out:st={duration-1}:d=1"
        elif camera_movement == "static":
            # Static with subtle lighting/color changes
            filter_complex = f"{base_filter}"
        else:
            # Default: subtle zoom
            filter_complex = f"{base_filter},zoompan=z='min(zoom+0.0005,1.1)':d={duration * 25}:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)'"

        # Add cinematic color grading and effects (SAME-FRAME - no regeneration)
        # Film grain, lighting changes, color grading
        filter_complex += ",eq=contrast=1.15:brightness=-0.03"
        filter_complex += ",hue=s=0.85"  # Slightly desaturated for cinematic look
        filter_complex += ",curves=preset=lighter"  # Cinematic curves
        # Add subtle film grain for cinematic feel
        filter_complex += ",noise=alls=20:allf=t+u"  # Subtle grain

        # Ensure input image path is absolute
        if not os.path.isabs(image_path):
            image_path = os.path.abspath(image_path)

        # Create video from image with high quality settings
        cmd = [
            self.ffmpeg_path,
            "-loop", "1",
            "-i", image_path,
            "-vf", filter_complex,
            "-t", str(duration),
            "-c:v", "libx264",
            "-preset", "slow",  # Better quality
            "-crf", "18",  # Lower CRF = higher quality (18 is high quality)
            "-pix_fmt", "yuv420p",
            "-r", "30",  # 30 fps for smooth motion
            "-movflags", "+faststart",
            "-y",
            output_path,
        ]

        try:
            result = subprocess.run(cmd, check=True, capture_output=True, timeout=60)
            if not os.path.exists(output_path):
                raise FileNotFoundError(f"FFmpeg did not create output file: {output_path}")
            # Return relative path for consistency
            return os.path.relpath(output_path, os.getcwd())
        except subprocess.CalledProcessError as e:
            error_msg = e.stderr.decode() if e.stderr else str(e)
            print(f"FFmpeg error: {error_msg}")
            print(f"Command: {' '.join(cmd)}")
            raise RuntimeError(f"FFmpeg failed to create scene video: {error_msg}")
        except subprocess.TimeoutExpired:
            raise RuntimeError("FFmpeg timed out while creating scene video")

    async def concat_videos(self, video_paths: List[str], output_path: str):
        """Concatenate multiple video files with re-encoding for better quality"""
        if not video_paths:
            return

        # Create concat file
        concat_file = "media/concat_list.txt"
        with open(concat_file, "w") as f:
            for video_path in video_paths:
                abs_path = os.path.abspath(video_path) if not os.path.isabs(video_path) else video_path
                # Use forward slashes for Windows compatibility
                abs_path = abs_path.replace("\\", "/")
                f.write(f"file '{abs_path}'\n")

        # Re-encode during concat for better quality and consistency
        cmd = [
            self.ffmpeg_path,
            "-f", "concat",
            "-safe", "0",
            "-i", concat_file,
            "-c:v", "libx264",
            "-preset", "slow",
            "-crf", "18",  # High quality
            "-c:a", "aac",
            "-b:a", "256k",
            "-movflags", "+faststart",
            "-y",
            output_path,
        ]

        try:
            result = subprocess.run(cmd, check=True, capture_output=True, timeout=120)
            if not os.path.exists(output_path):
                raise FileNotFoundError(f"FFmpeg did not create output file: {output_path}")
        except subprocess.CalledProcessError as e:
            error_msg = e.stderr.decode() if e.stderr else str(e)
            print(f"FFmpeg concat error: {error_msg}")
            raise RuntimeError(f"FFmpeg failed to concatenate videos: {error_msg}")

    async def add_audio_to_video(self, video_path: str, audio_files: List[str], output_path: str):
        """Add audio tracks to video"""
        if not audio_files:
            return

        # Ensure paths are absolute
        if not os.path.isabs(video_path):
            video_path = os.path.abspath(video_path)
        if not os.path.isabs(output_path):
            output_path = os.path.abspath(output_path)
        
        # Ensure output directory exists
        os.makedirs(os.path.dirname(output_path), exist_ok=True)

        # Combine audio files first
        audio_dir = os.path.join(os.getcwd(), "media", "audio")
        os.makedirs(audio_dir, exist_ok=True)
        combined_audio = os.path.join(audio_dir, "combined.wav")
        await self._combine_audio(audio_files, combined_audio)

        # Add audio to video
        cmd = [
            self.ffmpeg_path,
            "-i", video_path,
            "-i", combined_audio,
            "-c:v", "copy",
            "-c:a", "aac",
            "-map", "0:v:0",
            "-map", "1:a:0",
            "-shortest",
            "-y",
            output_path,
        ]

        try:
            result = subprocess.run(cmd, check=True, capture_output=True, timeout=120)
            if not os.path.exists(output_path):
                raise FileNotFoundError(f"FFmpeg did not create output file: {output_path}")
        except subprocess.CalledProcessError as e:
            error_msg = e.stderr.decode() if e.stderr else str(e)
            print(f"FFmpeg audio error: {error_msg}")
            raise RuntimeError(f"FFmpeg failed to add audio to video: {error_msg}")

    async def _combine_audio(self, audio_files: List[str], output_path: str):
        """Combine multiple audio files"""
        if not audio_files:
            return

        # Ensure output directory exists
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        if not os.path.isabs(output_path):
            output_path = os.path.abspath(output_path)

        # Create concat file for audio
        audio_dir = os.path.dirname(output_path)
        concat_file = os.path.join(audio_dir, "concat_list.txt")
        with open(concat_file, "w") as f:
            for audio_file in audio_files:
                abs_path = os.path.abspath(audio_file) if not os.path.isabs(audio_file) else audio_file
                if os.path.exists(abs_path):
                    # Use forward slashes for Windows compatibility
                    abs_path = abs_path.replace("\\", "/")
                    f.write(f"file '{abs_path}'\n")

        cmd = [
            self.ffmpeg_path,
            "-f", "concat",
            "-safe", "0",
            "-i", concat_file,
            "-c", "copy",
            "-y",
            output_path,
        ]

        try:
            result = subprocess.run(cmd, check=True, capture_output=True, timeout=120)
            if not os.path.exists(output_path):
                raise FileNotFoundError(f"FFmpeg did not create output file: {output_path}")
        except subprocess.CalledProcessError as e:
            error_msg = e.stderr.decode() if e.stderr else str(e)
            print(f"FFmpeg audio concat error: {error_msg}")
            raise RuntimeError(f"FFmpeg failed to combine audio: {error_msg}")

    async def finalize_video(self, video_path: str, output_path: str):
        """
        Finalize video: ensure 1080p, YouTube-ready format.
        """
        # Ensure paths are absolute
        if not os.path.isabs(video_path):
            video_path = os.path.abspath(video_path)
        if not os.path.isabs(output_path):
            output_path = os.path.abspath(output_path)
        
        # Ensure output directory exists
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        
        cmd = [
            self.ffmpeg_path,
            "-i", video_path,
            "-vf", "scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2:color=black",
            "-c:v", "libx264",
            "-preset", "slow",  # Better quality encoding
            "-crf", "18",  # High quality (lower = better, 18 is excellent)
            "-profile:v", "high",
            "-level", "4.0",
            "-c:a", "aac",
            "-b:a", "256k",  # Higher audio bitrate
            "-ar", "48000",  # Higher sample rate
            "-movflags", "+faststart",
            "-pix_fmt", "yuv420p",
            "-y",
            output_path,
        ]

        try:
            result = subprocess.run(cmd, check=True, capture_output=True, timeout=300)
            if not os.path.exists(output_path):
                raise FileNotFoundError(f"FFmpeg did not create output file: {output_path}")
            # Return relative path for consistency
            return os.path.relpath(output_path, os.getcwd())
        except subprocess.CalledProcessError as e:
            error_msg = e.stderr.decode() if e.stderr else str(e)
            print(f"FFmpeg finalize error: {error_msg}")
            raise RuntimeError(f"FFmpeg failed to finalize video: {error_msg}")
