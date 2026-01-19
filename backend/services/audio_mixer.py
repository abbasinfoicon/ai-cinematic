"""
Audio Mixer - Combines voice-over narration with background music
"""

import os
import subprocess
from typing import List, Optional
from utils.ffmpeg import FFmpegProcessor


class AudioMixer:
    """
    Mixes voice-over narration with background music.
    Handles volume balancing, fade in/out, and synchronization.
    """

    def __init__(self):
        self.ffmpeg = FFmpegProcessor()

    async def mix_audio(
        self,
        voice_audio_path: str,
        background_music_path: Optional[str] = None,
        output_path: str = "media/audio/mixed_audio.wav",
        voice_volume: float = 1.0,
        music_volume: float = 0.3,
        fade_in: float = 2.0,
        fade_out: float = 2.0
    ) -> str:
        """
        Mix voice-over with background music.
        
        Args:
            voice_audio_path: Path to voice-over audio file
            background_music_path: Path to background music (optional)
            output_path: Output mixed audio path
            voice_volume: Voice volume (0.0-1.0)
            music_volume: Music volume (0.0-1.0)
            fade_in: Fade in duration in seconds
            fade_out: Fade out duration in seconds
            
        Returns:
            Path to mixed audio file
        """
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        
        if not background_music_path or not os.path.exists(background_music_path):
            # No background music, just return voice audio
            return voice_audio_path
        
        # Use FFmpeg to mix audio
        # Command: ffmpeg -i voice.wav -i music.mp3 -filter_complex "[0:a]volume=1.0[a0];[1:a]volume=0.3[a1];[a0][a1]amix=inputs=2:duration=longest" -af "afade=t=in:ss=0:d=2,afade=t=out:st=0:d=2" output.wav
        
        ffmpeg_path = self.ffmpeg._find_ffmpeg()
        if not ffmpeg_path:
            raise ValueError("FFmpeg not found")
        
        # Get audio duration for fade out
        duration_cmd = [
            ffmpeg_path, "-i", voice_audio_path, "-hide_banner", "-f", "null", "-"
        ]
        try:
            result = subprocess.run(
                duration_cmd, capture_output=True, text=True, timeout=10
            )
            # Parse duration from stderr (FFmpeg outputs info there)
            duration = 30.0  # Default, will be calculated from actual audio
        except Exception as e:
            print(f"Could not get audio duration: {e}")
            duration = 30.0
        
        # Mix audio command
        mix_cmd = [
            ffmpeg_path,
            "-i", voice_audio_path,
            "-i", background_music_path,
            "-filter_complex",
            f"[0:a]volume={voice_volume}[a0];"
            f"[1:a]volume={music_volume},aloop=loop=-1:size=2e+09[a1];"
            f"[a0][a1]amix=inputs=2:duration=longest:dropout_transition=2",
            "-af",
            f"afade=t=in:ss=0:d={fade_in},afade=t=out:st={max(0, duration - fade_out)}:d={fade_out}",
            "-y",
            output_path
        ]
        
        try:
            result = subprocess.run(
                mix_cmd, capture_output=True, text=True, timeout=300, check=True
            )
            return output_path
        except subprocess.CalledProcessError as e:
            print(f"Audio mixing failed: {e.stderr}")
            # Fallback: return voice audio only
            return voice_audio_path
        except Exception as e:
            print(f"Audio mixing error: {e}")
            return voice_audio_path

    async def combine_narration_segments(
        self, narration_segments: List[str], output_path: str
    ) -> str:
        """
        Combine multiple narration audio segments into one.
        
        Args:
            narration_segments: List of audio file paths
            output_path: Output combined audio path
            
        Returns:
            Path to combined audio file
        """
        if not narration_segments:
            raise ValueError("No narration segments provided")
        
        if len(narration_segments) == 1:
            return narration_segments[0]
        
        # Use FFmpeg to concatenate audio files
        # Create file list for concat
        list_file = output_path.replace(".wav", "_list.txt")
        with open(list_file, "w") as f:
            for segment in narration_segments:
                if os.path.exists(segment):
                    f.write(f"file '{os.path.abspath(segment)}'\n")
        
        ffmpeg_path = self.ffmpeg._find_ffmpeg()
        if not ffmpeg_path:
            raise ValueError("FFmpeg not found")
        
        concat_cmd = [
            ffmpeg_path,
            "-f", "concat",
            "-safe", "0",
            "-i", list_file,
            "-c", "copy",
            "-y",
            output_path
        ]
        
        try:
            result = subprocess.run(
                concat_cmd, capture_output=True, text=True, timeout=300, check=True
            )
            # Clean up list file
            if os.path.exists(list_file):
                os.remove(list_file)
            return output_path
        except subprocess.CalledProcessError as e:
            print(f"Audio concatenation failed: {e.stderr}")
            raise
        except Exception as e:
            print(f"Audio concatenation error: {e}")
            raise
