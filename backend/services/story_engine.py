"""
Story generation engine using local LLM (prompt-based placeholder).
In production, this would integrate with a local LLM like Ollama, LlamaCpp, etc.
"""

import json
import os
from typing import Dict, List
from services.ai_providers.factory import AIProviderFactory
from services.ai_providers.base import BaseStoryGenerator


class StoryEngine(BaseStoryGenerator):
    """
    Generates structured stories in JSON format.
    This is a placeholder implementation that generates sample stories.
    In production, replace with actual LLM integration.
    """

    def __init__(self):
        # Lazy initialization to avoid circular imports
        self._ai_provider = None
        self._use_ai = None
        print("Story engine: Initialized (will use AI provider when generating)")
        
        self.genres = {
            "thriller": "suspenseful and intense",
            "horror": "frightening and atmospheric",
            "romantic": "emotional and heartfelt",
            "sad": "melancholic and touching",
            "adventure": "exciting and action-packed",
            "survival": "tense and resourceful",
            "history": "authentic and period-accurate",
            "mystery": "puzzling and investigative",
            "sci-fi": "futuristic and technological",
            "fantasy": "magical and imaginative",
        }

    async def generate_story(self, topic: str, genre: str, length: str, additional_context: str = None) -> Dict:
        """
        Generate a structured story.
        Returns JSON with title, scenes, dialogues, and characters.
        """
        # Initialize provider if not already done
        self._initialize_provider()
        
        # Try AI provider first if configured
        if self._use_ai and self._ai_provider:
            try:
                return await self._ai_provider.generate_story(topic, genre, length, additional_context)
            except Exception as e:
                print(f"AI story generation failed, using placeholder: {e}")
        
        # Fallback to placeholder generation
        genre_desc = self.genres.get(genre, "engaging")

        # Determine scene count based on length
        scene_count = 5 if length == "short" else 10

        # Generate story structure
        story = {
            "title": f"{genre.title()} Story: {topic[:50]}",
            "scenes": [],
            "characters": [],
        }

        # Generate characters (2-4 characters)
        num_characters = 3
        characters = []
        
        # Character names and roles based on genre
        character_templates = self._get_character_templates(genre, num_characters)
        
        for i in range(num_characters):
            char_id = f"char_{i+1}"
            characters.append(char_id)
            story["characters"].append(char_id)
            
            # Store character info for later generation
            # This will be used to create character records
            if not hasattr(self, '_pending_characters'):
                self._pending_characters = []
            self._pending_characters.append({
                "id": char_id,
                "name": character_templates[i]["name"],
                "gender": character_templates[i]["gender"],
                "ageGroup": character_templates[i]["ageGroup"],
                "role": character_templates[i]["role"],
            })

        # Generate scenes
        for scene_num in range(1, scene_count + 1):
            scene = {
                "description": f"Scene {scene_num}: A pivotal moment in the {genre} story about {topic}",
                "visualDescription": f"A cinematic {genre} scene showing {topic}. The atmosphere is {genre_desc}.",
                "dialogue": [],
                "cameraMovement": self._get_camera_movement(scene_num),
            }

            # Add dialogue for some scenes
            if scene_num % 2 == 0 or scene_num == 1:
                num_dialogues = 2 if length == "short" else 3
                for d_idx in range(num_dialogues):
                    char_idx = d_idx % num_characters
                    # Use character name from template
                    char_name = character_templates[char_idx]["name"] if char_idx < len(character_templates) else f"Character {char_idx + 1}"
                    dialogue = {
                        "characterId": characters[char_idx],
                        "characterName": char_name,
                        "text": f"This is dialogue from {char_name} in scene {scene_num}. The story continues about {topic}.",
                        "emotion": self._get_emotion(genre, scene_num),
                    }
                    scene["dialogue"].append(dialogue)

            story["scenes"].append(scene)

        return story

    def _get_camera_movement(self, scene_num: int) -> str:
        """Get camera movement type for scene"""
        movements = ["zoom", "pan", "static", "fade"]
        return movements[scene_num % len(movements)]

    def _get_emotion(self, genre: str, scene_num: int) -> str:
        """Get emotion based on genre and scene"""
        emotions_by_genre = {
            "thriller": ["tense", "anxious", "suspenseful"],
            "horror": ["fearful", "terrified", "nervous"],
            "romantic": ["loving", "passionate", "tender"],
            "sad": ["melancholic", "sorrowful", "nostalgic"],
            "adventure": ["excited", "determined", "brave"],
            "survival": ["desperate", "focused", "resilient"],
        }
        emotions = emotions_by_genre.get(genre, ["neutral", "calm", "focused"])
        return emotions[scene_num % len(emotions)]

    def _get_character_templates(self, genre: str, count: int) -> list:
        """Get character templates based on genre"""
        templates_by_genre = {
            "sad": [
                {"name": "Ramesh", "gender": "male", "ageGroup": "adult", "role": "Farmer"},
                {"name": "Priya", "gender": "female", "ageGroup": "adult", "role": "Wife"},
                {"name": "Amit", "gender": "male", "ageGroup": "child", "role": "Son"},
            ],
            "thriller": [
                {"name": "Detective", "gender": "male", "ageGroup": "adult", "role": "Investigator"},
                {"name": "Suspect", "gender": "male", "ageGroup": "adult", "role": "Mysterious Figure"},
                {"name": "Witness", "gender": "female", "ageGroup": "adult", "role": "Key Witness"},
            ],
            "romantic": [
                {"name": "Alex", "gender": "male", "ageGroup": "adult", "role": "Protagonist"},
                {"name": "Sarah", "gender": "female", "ageGroup": "adult", "role": "Love Interest"},
                {"name": "Friend", "gender": "male", "ageGroup": "adult", "role": "Best Friend"},
            ],
        }
        
        default_templates = [
            {"name": "Character 1", "gender": "male", "ageGroup": "adult", "role": "Main Character"},
            {"name": "Character 2", "gender": "female", "ageGroup": "adult", "role": "Supporting Character"},
            {"name": "Character 3", "gender": "male", "ageGroup": "adult", "role": "Secondary Character"},
        ]
        
        return templates_by_genre.get(genre, default_templates)[:count]

    async def generate_with_llm(self, prompt: str) -> Dict:
        """
        Placeholder for LLM integration.
        In production, this would call a local LLM like:
        - Ollama (ollama.generate())
        - LlamaCpp
        - Transformers pipeline
        """
        # Example integration:
        # import ollama
        # response = ollama.generate(model="llama2", prompt=prompt)
        # return json.loads(response["response"])
        pass
