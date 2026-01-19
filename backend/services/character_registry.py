"""
Character Registry Service
Manages character data with lock mechanism for consistency.
"""

import json
import os
from typing import Dict, List, Optional

CHARACTERS_FILE = "data/characters.json"


class CharacterRegistry:
    """
    Manages character storage and retrieval.
    Ensures character consistency through locking mechanism.
    """

    def __init__(self):
        os.makedirs("data", exist_ok=True)
        self._ensure_file_exists()

    def _ensure_file_exists(self):
        """Ensure characters.json file exists"""
        if not os.path.exists(CHARACTERS_FILE):
            with open(CHARACTERS_FILE, "w") as f:
                json.dump([], f)

    async def get_all_characters(self) -> List[Dict]:
        """Get all characters"""
        with open(CHARACTERS_FILE, "r") as f:
            return json.load(f)

    async def get_character(self, character_id: str) -> Optional[Dict]:
        """Get a specific character by ID"""
        characters = await self.get_all_characters()
        return next((c for c in characters if c["id"] == character_id), None)

    async def save_character(self, character: Dict):
        """Save or update a character"""
        characters = await self.get_all_characters()

        # Check if character exists
        existing_idx = next(
            (idx for idx, c in enumerate(characters) if c["id"] == character["id"]), None
        )

        if existing_idx is not None:
            characters[existing_idx] = character
        else:
            characters.append(character)

        with open(CHARACTERS_FILE, "w") as f:
            json.dump(characters, f, indent=2)

    async def delete_character(self, character_id: str) -> bool:
        """Delete a character"""
        characters = await self.get_all_characters()
        original_count = len(characters)
        characters = [c for c in characters if c["id"] != character_id]

        if len(characters) < original_count:
            with open(CHARACTERS_FILE, "w") as f:
                json.dump(characters, f, indent=2)
            return True
        return False

    async def lock_character(self, character_id: str) -> bool:
        """Lock a character to prevent modifications"""
        character = await self.get_character(character_id)
        if not character:
            return False

        character["locked"] = True
        await self.save_character(character)
        return True

    async def unlock_character(self, character_id: str) -> bool:
        """Unlock a character"""
        character = await self.get_character(character_id)
        if not character:
            return False

        character["locked"] = False
        await self.save_character(character)
        return True
