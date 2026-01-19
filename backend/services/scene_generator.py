"""
Scene Generator - Batch processes scenes and generates detailed cinematic prompts
"""

import asyncio
from typing import Dict, List, Optional
from services.ai_providers.factory import AIProviderFactory


class SceneGenerator:
    """
    Generates and processes scenes in batches for efficient processing.
    Handles 150-200 scenes with detailed cinematic descriptions.
    """

    def __init__(self):
        self.batch_size = 20  # Process 20 scenes at a time

    async def generate_scenes_batch(
        self, story_id: str, start_scene: int, end_scene: int, 
        topic: str, genre: str, characters: List[Dict]
    ) -> List[Dict]:
        """
        Generate a batch of scenes (for long-form videos).
        
        Args:
            story_id: Story ID
            start_scene: Starting scene number
            end_scene: Ending scene number
            topic: Story topic
            genre: Story genre
            characters: Character list
            
        Returns:
            List of scene dictionaries
        """
        scenes = []
        
        # Try AI provider for scene generation
        try:
            provider = AIProviderFactory.get_story_generator()
            if provider.__class__.__name__ != "StoryEngine":
                # Use AI to generate batch
                scenes = await self._generate_with_ai(
                    start_scene, end_scene, topic, genre, characters
                )
        except Exception as e:
            print(f"AI scene generation failed: {e}")
        
        # Fallback to structured generation
        if not scenes:
            scenes = await self._generate_structured_batch(
                start_scene, end_scene, topic, genre, characters
            )
        
        return scenes

    async def _generate_with_ai(
        self, start_scene: int, end_scene: int, topic: str, genre: str, characters: List[Dict]
    ) -> List[Dict]:
        """Generate scenes using AI provider"""
        # This would call AI provider to generate scenes
        # For now, return empty to use structured generation
        return []

    async def _generate_structured_batch(
        self, start_scene: int, end_scene: int, topic: str, genre: str, characters: List[Dict]
    ) -> List[Dict]:
        """Generate structured scenes"""
        scenes = []
        
        for scene_num in range(start_scene, end_scene + 1):
            scene = {
                "sceneNumber": scene_num,
                "title": f"Scene {scene_num}",
                "description": f"Scene {scene_num} of the {genre} story about {topic}",
                "cinematicPrompt": f"Cinematic {genre} scene: {topic}",
                "cameraAngle": "medium",
                "lighting": "natural",
                "mood": genre,
                "duration": 10,
                "dialogue": [],
                "visualDescription": f"A {genre} scene showing {topic}"
            }
            scenes.append(scene)
        
        return scenes

    async def process_all_scenes(
        self, total_scenes: int, topic: str, genre: str, characters: List[Dict]
    ) -> List[Dict]:
        """
        Process all scenes in batches.
        Returns list of all scenes.
        """
        all_scenes = []
        
        # Process in batches
        for batch_start in range(1, total_scenes + 1, self.batch_size):
            batch_end = min(batch_start + self.batch_size - 1, total_scenes)
            
            batch_scenes = await self.generate_scenes_batch(
                story_id="",  # Will be set by caller
                start_scene=batch_start,
                end_scene=batch_end,
                topic=topic,
                genre=genre,
                characters=characters
            )
            
            all_scenes.extend(batch_scenes)
            
            # Yield progress (can be used for progress tracking)
            progress = (batch_end / total_scenes) * 100
            print(f"Scene generation progress: {progress:.1f}% ({batch_end}/{total_scenes})")
        
        return all_scenes
