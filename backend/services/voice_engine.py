"""
Voice Generation Engine using Coqui TTS
Generates realistic human-like voices for characters.
"""

import os
from typing import Optional
import asyncio
from services.ai_providers.factory import AIProviderFactory
from services.ai_providers.base import BaseVoiceGenerator

# Coqui TTS imports (commented for now, uncomment when TTS is installed)
# from TTS.api import TTS


class VoiceEngine(BaseVoiceGenerator):
    """
    Manages voice generation using Coqui TTS.
    Each character has a fixed voice profile.
    """

    def __init__(self):
        self.tts_initialized = False
        self.tts_model = None
        self.voice_cache = {}  # Cache for character voices
        
        # Try free TTS first (no API keys needed)
        try:
            from services.free_tts import get_free_tts
            self.free_tts = get_free_tts()
            if self.free_tts:
                print(f"Using free TTS: {self.free_tts.__class__.__name__}")
                self.use_free_tts = True
            else:
                self.use_free_tts = False
                print("No free TTS available. Install edge-tts: pip install edge-tts")
        except Exception as e:
            print(f"Failed to initialize free TTS: {e}")
            self.use_free_tts = False
        
        # Try paid AI provider only if explicitly configured (free TTS is preferred)
        self.use_ai = False
        try:
            configured_provider = os.getenv("AI_VOICE_PROVIDER", "").lower()
            # Only use paid provider if explicitly set to "openai"
            if configured_provider == "openai":
                provider = AIProviderFactory.get_voice_generator()
                if provider.__class__.__name__ == "OpenAIVoiceGenerator":
                    self.ai_provider = provider
                    self.use_ai = True
                    print("Using OpenAI TTS (paid) - free TTS disabled")
        except Exception as e:
            print(f"Failed to initialize paid AI voice provider: {e}")
            self.use_ai = False

    async def initialize_tts(self):
        """Initialize Coqui TTS model"""
        try:
            # Initialize TTS
            # self.tts_model = TTS(model_name="tts_models/en/ljspeech/tacotron2-DDC", gpu=False)
            # self.tts_initialized = True
            print("TTS initialization placeholder - install Coqui TTS to enable")
        except Exception as e:
            print(f"Failed to initialize TTS: {e}")

    async def generate_voice(
        self, character_id: str, text: str, emotion: Optional[str] = None, voice_type: Optional[str] = None
    ) -> str:
        """
        Generate voice audio for a character.
        Returns path to generated audio file.
        """
        # Get character voice profile
        voice_profile = await self._get_voice_profile(character_id)
        voice_type = voice_type or voice_profile.get("speaker", "neutral")
        
        # Priority 1: Use free TTS (no API keys, no cost)
        if self.use_free_tts and hasattr(self, 'free_tts') and self.free_tts:
            try:
                print(f"Generating voice using free TTS: {self.free_tts.__class__.__name__}")
                return await self.free_tts.generate_voice(character_id, text, emotion, voice_type)
            except Exception as e:
                print(f"Free TTS generation failed: {e}")
                # Fall through to next option
        
        # Priority 2: Try paid AI provider only if explicitly configured
        if self.use_ai and hasattr(self, 'ai_provider'):
            try:
                return await self.ai_provider.generate_voice(character_id, text, emotion, voice_type)
            except Exception as e:
                print(f"Paid AI voice generation failed: {e}")
                # Fall through to placeholder

        # Priority 3: Fallback to placeholder (silence)
        print("WARNING: No TTS available. Generating silent audio. Install edge-tts for free voice: pip install edge-tts")
        
        # Create output directory
        os.makedirs("media/audio", exist_ok=True)
        output_path = f"media/audio/{character_id}_{hash(text)}.wav"

        # Placeholder: create minimal valid WAV file (silence)
        import struct
        
        sample_rate = 44100
        duration = max(1, len(text) * 0.1)  # Rough estimate: 0.1s per character, min 1s
        num_samples = int(sample_rate * duration)
        
        # WAV file header
        wav_header = struct.pack('<4sI4s', b'RIFF', 36 + num_samples * 2, b'WAVE')
        wav_header += struct.pack('<4sIHHIIHH', b'fmt ', 16, 1, 1, sample_rate, sample_rate * 2, 2, 16)
        wav_header += struct.pack('<4sI', b'data', num_samples * 2)
        
        # Write silence (zeros)
        with open(output_path, "wb") as f:
            f.write(wav_header)
            f.write(b'\x00' * (num_samples * 2))

        return output_path

    async def _get_voice_profile(self, character_id: str) -> dict:
        """Get or create voice profile for character"""
        if character_id not in self.voice_cache:
            # Load character data to get voice type
            from services.character_registry import CharacterRegistry

            registry = CharacterRegistry()
            character = await registry.get_character(character_id)

            if character:
                voice_type = character.get("voiceType", "neutral")
                self.voice_cache[character_id] = {
                    "speaker": voice_type,
                    "character_id": character_id,
                }
            else:
                self.voice_cache[character_id] = {
                    "speaker": "neutral",
                    "character_id": character_id,
                }

        return self.voice_cache[character_id]

    async def generate_scene_audio(self, scene_dialogues: list, character_id: str) -> str:
        """
        Generate combined audio for all dialogues in a scene.
        Returns path to combined audio file.
        """
        audio_files = []

        for dialogue in scene_dialogues:
            if dialogue["characterId"] == character_id:
                audio_path = await self.generate_voice(
                    character_id, dialogue["text"], dialogue.get("emotion")
                )
                audio_files.append(audio_path)

        # Combine audio files using FFmpeg
        if audio_files:
            output_path = f"media/audio/scene_{character_id}.wav"
            await self._combine_audio_files(audio_files, output_path)
            return output_path

        return ""

    async def _combine_audio_files(self, audio_files: list, output_path: str):
        """Combine multiple audio files into one"""
        # Placeholder for FFmpeg audio concatenation
        # In production, use ffmpeg to concatenate audio files
        pass
