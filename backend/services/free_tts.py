"""
Free TTS Providers - Edge TTS (Microsoft), gTTS (Google)
No API keys required, completely free
"""

import os
import asyncio
from typing import Optional
import aiohttp
import subprocess
import sys


class EdgeTTSGenerator:
    """
    Microsoft Edge TTS - Free, high-quality, no API key required
    Uses edge-tts library (Python wrapper for Edge browser TTS)
    """

    def __init__(self):
        self.available = self._check_available()

    def _check_available(self) -> bool:
        """Check if edge-tts is available"""
        try:
            import edge_tts
            return True
        except ImportError:
            return False

    async def generate_voice(
        self, character_id: str, text: str, emotion: Optional[str] = None, voice_type: Optional[str] = None
    ) -> str:
        """Generate voice using Edge TTS"""
        if not self.available:
            raise ImportError("edge-tts not installed. Run: pip install edge-tts")
        
        import edge_tts
        
        output_dir = os.path.join(os.getcwd(), "media", "audio")
        os.makedirs(output_dir, exist_ok=True)
        output_path = os.path.join(output_dir, f"{character_id}_{hash(text)}.mp3")
        
        # Map voice types to Edge TTS voices
        # Edge TTS has many voices - we'll use common ones
        voice_map = {
            "deep_male": "en-US-GuyNeural",  # Deep male voice
            "soft_female": "en-US-AriaNeural",  # Soft female voice
            "neutral": "en-US-JennyNeural",  # Neutral female voice
            "narrator": "en-US-ChristopherNeural",  # Narrator voice
            "male": "en-US-BrianNeural",
            "female": "en-US-AriaNeural",
        }
        
        # Default voice selection
        voice_name = voice_map.get(voice_type or "neutral", "en-US-JennyNeural")
        
        # Generate speech
        communicate = edge_tts.Communicate(text, voice_name)
        await communicate.save(output_path)
        
        return output_path


class GTTSGenerator:
    """
    Google Text-to-Speech (gTTS) - Free, simple, requires internet
    """

    def __init__(self):
        self.available = self._check_available()

    def _check_available(self) -> bool:
        """Check if gTTS is available"""
        try:
            from gtts import gTTS
            return True
        except ImportError:
            return False

    async def generate_voice(
        self, character_id: str, text: str, emotion: Optional[str] = None, voice_type: Optional[str] = None
    ) -> str:
        """Generate voice using gTTS"""
        if not self.available:
            raise ImportError("gTTS not installed. Run: pip install gtts")
        
        from gtts import gTTS
        
        output_dir = os.path.join(os.getcwd(), "media", "audio")
        os.makedirs(output_dir, exist_ok=True)
        output_path = os.path.join(output_dir, f"{character_id}_{hash(text)}.mp3")
        
        # gTTS language mapping
        lang_map = {
            "deep_male": "en",  # gTTS doesn't support voice selection, just language
            "soft_female": "en",
            "neutral": "en",
            "narrator": "en",
        }
        
        lang = lang_map.get(voice_type or "neutral", "en")
        
        # Generate speech (gTTS is synchronous, so we run it in executor)
        loop = asyncio.get_event_loop()
        tts = await loop.run_in_executor(
            None,
            lambda: gTTS(text=text, lang=lang, slow=False)
        )
        
        # Save to file
        await loop.run_in_executor(
            None,
            lambda: tts.save(output_path)
        )
        
        return output_path


class PyTTSX3Generator:
    """
    pyttsx3 - Offline TTS, completely free, no internet required
    Uses system TTS engines (Windows SAPI5, macOS NSSpeechSynthesizer, Linux espeak)
    """

    def __init__(self):
        self.available = self._check_available()
        self.engine = None
        if self.available:
            self._init_engine()

    def _check_available(self) -> bool:
        """Check if pyttsx3 is available"""
        try:
            import pyttsx3
            return True
        except ImportError:
            return False

    def _init_engine(self):
        """Initialize pyttsx3 engine"""
        try:
            import pyttsx3
            self.engine = pyttsx3.init()
        except Exception as e:
            print(f"Failed to initialize pyttsx3: {e}")
            self.available = False

    async def generate_voice(
        self, character_id: str, text: str, emotion: Optional[str] = None, voice_type: Optional[str] = None
    ) -> str:
        """Generate voice using pyttsx3"""
        if not self.available or not self.engine:
            raise ImportError("pyttsx3 not installed. Run: pip install pyttsx3")
        
        output_dir = os.path.join(os.getcwd(), "media", "audio")
        os.makedirs(output_dir, exist_ok=True)
        output_path = os.path.join(output_dir, f"{character_id}_{hash(text)}.wav")
        
        # Configure voice based on type
        voices = self.engine.getProperty('voices')
        
        if voice_type == "deep_male" or voice_type == "male":
            # Try to find a male voice
            for voice in voices:
                if 'male' in voice.name.lower() or 'guy' in voice.name.lower():
                    self.engine.setProperty('voice', voice.id)
                    break
        elif voice_type == "soft_female" or voice_type == "female":
            # Try to find a female voice
            for voice in voices:
                if 'female' in voice.name.lower() or 'zira' in voice.name.lower():
                    self.engine.setProperty('voice', voice.id)
                    break
        
        # Set speech rate (slightly slower for better quality)
        self.engine.setProperty('rate', 150)
        
        # Save to file
        loop = asyncio.get_event_loop()
        await loop.run_in_executor(
            None,
            lambda: self.engine.save_to_file(text, output_path)
        )
        
        # Wait for file to be created
        await loop.run_in_executor(None, self.engine.runAndWait)
        
        return output_path


# Factory function to get best available free TTS
def get_free_tts():
    """Get the best available free TTS provider"""
    # Priority: Edge TTS > gTTS > pyttsx3
    edge_tts = EdgeTTSGenerator()
    if edge_tts.available:
        return edge_tts
    
    gtts = GTTSGenerator()
    if gtts.available:
        return gtts
    
    pyttsx3 = PyTTSX3Generator()
    if pyttsx3.available:
        return pyttsx3
    
    return None
