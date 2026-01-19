"""
Base classes for AI provider integrations
"""

from abc import ABC, abstractmethod
from typing import Dict, Optional, List


class BaseImageGenerator(ABC):
    """Base class for image generation providers"""

    @abstractmethod
    async def generate_character_image(
        self, character_id: str, name: str, gender: str, age_group: str, role: str, description: Optional[str] = None
    ) -> str:
        """Generate character image, returns file path"""
        pass


class BaseVoiceGenerator(ABC):
    """Base class for voice generation providers"""

    @abstractmethod
    async def generate_voice(
        self, character_id: str, text: str, emotion: Optional[str] = None, voice_type: Optional[str] = None
    ) -> str:
        """Generate voice audio, returns file path"""
        pass


class BaseStoryGenerator(ABC):
    """Base class for story generation providers"""

    @abstractmethod
    async def generate_story(
        self, topic: str, genre: str, length: str, additional_context: Optional[str] = None
    ) -> Dict:
        """Generate story structure, returns story dict"""
        pass


class BaseCharacterGenerator(ABC):
    """Base class for character generation providers"""

    @abstractmethod
    async def generate_character(
        self, name: str, role: str, genre: str, description: Optional[str] = None
    ) -> Dict:
        """Generate character details, returns character dict"""
        pass
