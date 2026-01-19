"""
Character Identity Lock System
Ensures characters maintain visual and voice consistency throughout the video
Similar to Google Flow's character consistency
"""

import os
from typing import Dict, List, Optional
from services.character_registry import CharacterRegistry
from services.image_generator import ImageGenerator
from services.voice_engine import VoiceEngine


class CharacterIdentityLock:
    """
    Manages character identity lock:
    - Single master reference image per character
    - Fixed voice profile per character
    - Never regenerates or changes character appearance
    - Persists across entire video
    """

    def __init__(self):
        self.character_registry = CharacterRegistry()
        self.image_generator = ImageGenerator()
        self.voice_engine = VoiceEngine()
        self.locked_characters: Dict[str, Dict] = {}

    async def lock_character(
        self,
        character_id: str,
        name: str,
        gender: str,
        age_group: str,
        role: str,
        description: Optional[str] = None,
        voice_type: Optional[str] = None
    ) -> Dict:
        """
        Lock a character's identity.
        Creates or retrieves master reference image and voice profile.
        Once locked, character never changes.
        
        Returns:
        {
            "id": character_id,
            "name": name,
            "referenceImageUrl": "path/to/master/image.jpg",
            "voiceProfile": {...},
            "locked": True
        }
        """
        # Check if character already exists and is locked
        existing = await self.character_registry.get_character(character_id)
        if existing and existing.get("locked"):
            print(f"Character {name} ({character_id}) already locked - using existing identity")
            return existing

        # Generate or retrieve master reference image (ONCE)
        print(f"Locking character identity for {name} ({character_id})...")
        
        if existing and existing.get("referenceImageUrl"):
            # Use existing image
            reference_image_url = existing["referenceImageUrl"]
            print(f"Using existing reference image: {reference_image_url}")
        else:
            # Generate new master reference image (only once)
            print(f"Generating master reference image for {name}...")
            image_path = await self.image_generator.generate_character_image(
                character_id=character_id,
                name=name,
                gender=gender,
                age_group=age_group,
                role=role,
                description=description
            )
            
            # Convert to URL
            reference_image_url = f"http://localhost:8000/media/characters/{character_id}.jpg"
            print(f"Master reference image created: {image_path}")

        # Determine voice type
        if not voice_type:
            voice_type = self._determine_voice_type(gender, age_group, role)

        # Create/update character record with lock
        character_data = {
            "id": character_id,
            "name": name,
            "gender": gender,
            "ageGroup": age_group,
            "role": role,
            "referenceImageUrl": reference_image_url,
            "voiceType": voice_type,
            "locked": True,  # CRITICAL: Lock the character
            "description": description or f"{name}, a {age_group} {gender} {role}",
        }

        await self.character_registry.save_character(character_data)
        
        # Store in memory for quick access
        self.locked_characters[character_id] = character_data
        
        print(f"✅ Character {name} locked with identity:")
        print(f"   Image: {reference_image_url}")
        print(f"   Voice: {voice_type}")
        
        return character_data

    async def get_locked_character(self, character_id: str) -> Optional[Dict]:
        """Get locked character identity"""
        # Check memory first
        if character_id in self.locked_characters:
            return self.locked_characters[character_id]
        
        # Check registry
        character = await self.character_registry.get_character(character_id)
        if character and character.get("locked"):
            self.locked_characters[character_id] = character
            return character
        
        return None

    async def ensure_all_characters_locked(self, characters: List[Dict]) -> List[Dict]:
        """Ensure all characters in a story are locked"""
        locked = []
        
        for char_data in characters:
            char_id = char_data.get("id")
            if not char_id:
                continue
            
            # Lock character if not already locked
            locked_char = await self.lock_character(
                character_id=char_id,
                name=char_data.get("name", f"Character {char_id}"),
                gender=char_data.get("gender", "male"),
                age_group=char_data.get("ageGroup", "adult"),
                role=char_data.get("role", "Character"),
                description=char_data.get("description"),
                voice_type=char_data.get("voiceType")
            )
            
            locked.append(locked_char)
        
        return locked

    def _determine_voice_type(self, gender: str, age_group: str, role: str) -> str:
        """Determine appropriate voice type for character"""
        # Voice type mapping
        if gender == "male":
            if age_group == "elder":
                return "deep_male"
            elif age_group == "child":
                return "neutral"  # Children use neutral
            else:
                return "deep_male"
        elif gender == "female":
            if age_group == "elder":
                return "soft_female"
            elif age_group == "child":
                return "neutral"
            else:
                return "soft_female"
        else:
            return "neutral"

    async def verify_consistency(self, character_id: str) -> bool:
        """Verify character consistency is maintained"""
        character = await self.get_locked_character(character_id)
        if not character:
            return False
        
        # Check if image exists
        image_url = character.get("referenceImageUrl", "")
        if image_url:
            # Extract file path
            if image_url.startswith("http://"):
                file_path = image_url.replace("http://localhost:8000/", "")
            else:
                file_path = image_url
            
            abs_path = os.path.abspath(file_path)
            if not os.path.exists(abs_path):
                print(f"WARNING: Character {character_id} reference image missing: {abs_path}")
                return False
        
        # Check if locked
        if not character.get("locked"):
            print(f"WARNING: Character {character_id} is not locked!")
            return False
        
        return True
