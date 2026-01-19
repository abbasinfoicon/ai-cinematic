"""
Cinematic Story Engine - Generates full narratives and splits into 150-200 scenes
Each scene is 8-12 seconds with detailed cinematic prompts
"""

import json
import math
from typing import Dict, List, Optional
from services.ai_providers.factory import AIProviderFactory
from services.ai_providers.base import BaseStoryGenerator


class CinematicStoryEngine:
    """
    Generates full cinematic narratives (10-40 minutes) with 150-200 scenes.
    Each scene includes detailed visual prompts, camera angles, lighting, mood.
    """

    def __init__(self):
        # Try to use configured AI provider
        try:
            provider = AIProviderFactory.get_story_generator()
            if provider.__class__.__name__ != "StoryEngine":
                self.ai_provider = provider
                self.use_ai = True
            else:
                self.use_ai = False
        except Exception as e:
            print(f"Failed to initialize AI story provider: {e}")
            self.use_ai = False

    async def generate_full_narrative(
        self, topic: str, genre: str, target_duration_minutes: int = 30, additional_context: Optional[str] = None
    ) -> Dict:
        """
        Generate a full cinematic narrative.
        
        Args:
            topic: Story topic/idea
            genre: Story genre (sad, emotional, realistic, thriller, etc.)
            target_duration_minutes: Target video length (10-40 minutes)
            additional_context: Additional story context
            
        Returns:
            Dict with title, full_narrative, scenes (150-200), characters
        """
        # Calculate scene count: 8-12 seconds per scene, target duration
        # Use average 10 seconds per scene
        seconds_per_scene = 10
        total_seconds = target_duration_minutes * 60
        scene_count = max(150, min(200, math.ceil(total_seconds / seconds_per_scene)))

        # Try AI provider first
        if self.use_ai and hasattr(self, 'ai_provider'):
            try:
                return await self._generate_with_ai(topic, genre, scene_count, additional_context)
            except Exception as e:
                print(f"AI story generation failed, using placeholder: {e}")

        # Fallback to structured generation
        return await self._generate_structured_story(topic, genre, scene_count, additional_context)

    async def _generate_with_ai(
        self, topic: str, genre: str, scene_count: int, additional_context: Optional[str] = None
    ) -> Dict:
        """Generate story using AI provider (Gemini/OpenAI/Flowise)"""
        prompt = f"""Generate a complete cinematic {genre} story about: {topic}

Requirements:
- Create a full narrative story (10-40 minutes when filmed)
- Split into exactly {scene_count} scenes
- Each scene should be 8-12 seconds when filmed
- Include detailed cinematic visual descriptions
- Include camera angles, lighting, mood, environment
- Include character dialogue and narration where appropriate
- Make it emotional, realistic, and Netflix documentary style

Return JSON format:
{{
  "title": "Story Title",
  "fullNarrative": "Complete story summary (2-3 paragraphs)",
  "characters": [
    {{"id": "char_1", "name": "Name", "gender": "male/female", "ageGroup": "adult", "role": "Role"}}
  ],
  "scenes": [
    {{
      "sceneNumber": 1,
      "title": "Scene Title",
      "description": "What happens in this scene",
      "cinematicPrompt": "Detailed visual description: camera angle, lighting, mood, environment, composition",
      "cameraAngle": "wide/medium/close-up/extreme-close-up/dutch-angle/aerial",
      "lighting": "natural/golden-hour/dramatic/low-key/high-key",
      "mood": "melancholic/hopeful/tense/peaceful",
      "duration": 10,
      "narration": "Optional narration text",
      "dialogue": [
        {{"characterId": "char_1", "characterName": "Name", "text": "Dialogue", "emotion": "sad"}}
      ]
    }}
  ]
}}"""

        if additional_context:
            prompt += f"\n\nAdditional context: {additional_context}"

        # Use AI provider to generate
        if hasattr(self.ai_provider, 'generate_story'):
            result = await self.ai_provider.generate_story(topic, genre, "long", prompt)
            return result
        else:
            # If provider doesn't support full generation, use structured approach
            return await self._generate_structured_story(topic, genre, scene_count, additional_context)

    async def _generate_structured_story(
        self, topic: str, genre: str, scene_count: int, additional_context: Optional[str] = None
    ) -> Dict:
        """Generate structured story with cinematic scenes (placeholder)"""
        
        # Generate characters
        characters = self._generate_characters(genre)
        
        # Generate full narrative structure
        narrative_parts = self._generate_narrative_parts(topic, genre, scene_count)
        
        # Generate scenes
        scenes = []
        for i in range(scene_count):
            scene = self._generate_cinematic_scene(
                scene_number=i + 1,
                total_scenes=scene_count,
                topic=topic,
                genre=genre,
                narrative_part=narrative_parts.get(i, {}),
                characters=characters
            )
            scenes.append(scene)

        return {
            "title": f"{genre.title()} Story: {topic[:50]}",
            "fullNarrative": self._create_full_narrative(topic, genre, narrative_parts),
            "characters": [{"id": c["id"], "name": c["name"], "gender": c["gender"], 
                          "ageGroup": c["ageGroup"], "role": c["role"]} for c in characters],
            "scenes": scenes
        }

    def _generate_characters(self, genre: str) -> List[Dict]:
        """Generate characters based on genre"""
        character_templates = {
            "sad": [
                {"id": "char_1", "name": "Ramesh", "gender": "male", "ageGroup": "adult", "role": "Farmer"},
                {"id": "char_2", "name": "Priya", "gender": "female", "ageGroup": "adult", "role": "Wife"},
                {"id": "char_3", "name": "Amit", "gender": "male", "ageGroup": "child", "role": "Son"},
            ],
            "emotional": [
                {"id": "char_1", "name": "Sarah", "gender": "female", "ageGroup": "adult", "role": "Protagonist"},
                {"id": "char_2", "name": "David", "gender": "male", "ageGroup": "adult", "role": "Supporting Character"},
            ],
            "realistic": [
                {"id": "char_1", "name": "John", "gender": "male", "ageGroup": "adult", "role": "Main Character"},
                {"id": "char_2", "name": "Maria", "gender": "female", "ageGroup": "adult", "role": "Secondary Character"},
            ],
        }
        
        return character_templates.get(genre, character_templates["realistic"])

    def _generate_narrative_parts(self, topic: str, genre: str, scene_count: int) -> Dict:
        """Generate narrative structure divided into parts"""
        # Divide story into acts (beginning, middle, end)
        act1_end = scene_count // 3
        act2_end = (scene_count * 2) // 3
        
        parts = {}
        for i in range(scene_count):
            if i < act1_end:
                parts[i] = {"act": "beginning", "theme": "introduction", "tension": "low"}
            elif i < act2_end:
                parts[i] = {"act": "middle", "theme": "development", "tension": "high"}
            else:
                parts[i] = {"act": "end", "theme": "resolution", "tension": "medium"}
        
        return parts

    def _generate_cinematic_scene(
        self, scene_number: int, total_scenes: int, topic: str, genre: str, 
        narrative_part: Dict, characters: List[Dict]
    ) -> Dict:
        """Generate a single cinematic scene with detailed prompts"""
        
        # Camera angles
        camera_angles = ["wide", "medium", "close-up", "extreme-close-up", "dutch-angle", "aerial"]
        camera_angle = camera_angles[scene_number % len(camera_angles)]
        
        # Lighting based on genre and scene position
        lighting_options = {
            "sad": ["low-key", "natural", "golden-hour", "dramatic"],
            "emotional": ["golden-hour", "natural", "soft", "dramatic"],
            "realistic": ["natural", "available-light", "documentary-style"],
        }
        lighting = lighting_options.get(genre, ["natural"])[scene_number % len(lighting_options.get(genre, ["natural"]))]
        
        # Mood
        moods = {
            "sad": ["melancholic", "nostalgic", "sorrowful", "contemplative"],
            "emotional": ["hopeful", "tender", "passionate", "reflective"],
            "realistic": ["authentic", "raw", "documentary", "cinematic"],
        }
        mood = moods.get(genre, ["neutral"])[scene_number % len(moods.get(genre, ["neutral"]))]
        
        # Generate scene description
        act = narrative_part.get("act", "middle")
        scene_title = f"Scene {scene_number}: {act.title()}"
        description = f"A pivotal moment in the {genre} story about {topic}. This scene is part of the {act}."
        
        # Cinematic prompt
        cinematic_prompt = (
            f"{camera_angle.title()} shot. {lighting.replace('-', ' ').title()} lighting. "
            f"{mood.title()} mood. Cinematic composition. "
            f"Netflix documentary style. Professional cinematography."
        )
        
        # Duration (8-12 seconds)
        duration = 8 + (scene_number % 5)  # Varies between 8-12
        
        # Dialogue (every 3-5 scenes)
        dialogue = []
        if scene_number % 4 == 0 or scene_number == 1:
            char = characters[scene_number % len(characters)]
            dialogue.append({
                "characterId": char["id"],
                "characterName": char["name"],
                "text": f"This is dialogue from {char['name']} in scene {scene_number}.",
                "emotion": mood
            })
        
        # Narration (occasional)
        narration = None
        if scene_number % 10 == 0:
            narration = f"Narration for scene {scene_number}: The story continues about {topic}."
        
        return {
            "sceneNumber": scene_number,
            "title": scene_title,
            "description": description,
            "cinematicPrompt": cinematic_prompt,
            "cameraAngle": camera_angle,
            "lighting": lighting,
            "mood": mood,
            "duration": duration,
            "narration": narration,
            "dialogue": dialogue,
            "visualDescription": f"A {genre} scene showing {topic}. {cinematic_prompt}"
        }

    def _create_full_narrative(self, topic: str, genre: str, narrative_parts: Dict) -> str:
        """Create full narrative summary"""
        return (
            f"This is a {genre} story about {topic}. "
            f"The narrative unfolds through multiple acts, exploring themes of human experience, "
            f"emotion, and realism. The story is told through cinematic scenes that capture "
            f"the essence of the {genre} genre with professional documentary-style cinematography."
        )
