"""
Story Storage Service
Manages story data persistence.
"""

import json
import os
from typing import Dict, List, Optional

STORIES_FILE = "data/stories.json"


class StoryStorage:
    """Manages story storage and retrieval"""

    def __init__(self):
        os.makedirs("data", exist_ok=True)
        self._ensure_file_exists()

    def _ensure_file_exists(self):
        """Ensure stories.json file exists"""
        if not os.path.exists(STORIES_FILE):
            with open(STORIES_FILE, "w") as f:
                json.dump([], f)

    async def save_story(self, story: Dict):
        """Save or update a story"""
        stories = await self.get_all_stories()

        # Check if story exists
        existing_idx = next(
            (idx for idx, s in enumerate(stories) if s["id"] == story["id"]), None
        )

        if existing_idx is not None:
            stories[existing_idx] = story
        else:
            stories.append(story)

        with open(STORIES_FILE, "w") as f:
            json.dump(stories, f, indent=2)

    async def get_story(self, story_id: str) -> Optional[Dict]:
        """Get a specific story by ID"""
        stories = await self.get_all_stories()
        return next((s for s in stories if s["id"] == story_id), None)

    async def get_all_stories(self) -> List[Dict]:
        """Get all stories"""
        with open(STORIES_FILE, "r") as f:
            return json.load(f)
