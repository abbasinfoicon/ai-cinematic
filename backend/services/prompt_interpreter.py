"""
Prompt Interpreter - Converts user text into structured JSON
Similar to Google Flow's interpretation step (invisible to user)
"""

import re
import json
from typing import Dict, List, Optional
from services.ai_providers.factory import AIProviderFactory


class PromptInterpreter:
    """
    Interprets user text prompt and extracts:
    - Characters (with names, roles, descriptions)
    - Scenes (with descriptions, dialogue, emotion)
    - Pacing and structure
    - Mood and tone
    """

    def __init__(self):
        # Try to use AI provider for interpretation
        try:
            provider = AIProviderFactory.get_story_generator()
            if provider.__class__.__name__ != "StoryEngine":
                self.ai_provider = provider
                self.use_ai = True
            else:
                self.use_ai = False
        except Exception as e:
            print(f"Failed to initialize AI interpreter: {e}")
            self.use_ai = False

    async def interpret_prompt(
        self,
        prompt: str,
        genre: str = "cinematic",
        mood: str = "neutral",
        style: str = "cinematic",
        target_duration_minutes: int = 20
    ) -> Dict:
        """
        Interpret user prompt and convert to structured format.
        
        Returns:
        {
            "title": "Story title",
            "fullNarrative": "Complete story",
            "characters": [
                {
                    "id": "char_1",
                    "name": "Ramesh",
                    "gender": "male",
                    "ageGroup": "adult",
                    "role": "Farmer",
                    "description": "Character description",
                    "voiceType": "deep_male"
                }
            ],
            "scenes": [
                {
                    "sceneNumber": 1,
                    "title": "Scene title",
                    "description": "What happens",
                    "cinematicPrompt": "Visual description",
                    "cameraAngle": "wide",
                    "lighting": "natural",
                    "mood": "melancholic",
                    "duration": 10,
                    "dialogue": [
                        {
                            "characterId": "char_1",
                            "characterName": "Ramesh",
                            "text": "Dialogue text",
                            "emotion": "sad"
                        }
                    ],
                    "narration": "Optional narration"
                }
            ],
            "detectedMood": "melancholic",
            "detectedPacing": "slow",
            "detectedGenre": "drama"
        }
        """
        # Try AI provider first
        if self.use_ai and hasattr(self, 'ai_provider'):
            try:
                return await self._interpret_with_ai(prompt, genre, mood, style, target_duration_minutes)
            except Exception as e:
                print(f"AI interpretation failed: {e}")

        # Fallback to rule-based interpretation
        return await self._interpret_rule_based(prompt, genre, mood, style, target_duration_minutes)

    async def _interpret_with_ai(
        self, prompt: str, genre: str, mood: str, style: str, target_duration_minutes: int
    ) -> Dict:
        """Interpret using AI provider"""
        # Calculate scene count
        seconds_per_scene = 10
        total_seconds = target_duration_minutes * 60
        scene_count = max(150, min(200, int(total_seconds / seconds_per_scene)))

        interpretation_prompt = f"""Analyze this story prompt and extract all information:

PROMPT:
{prompt}

GENRE: {genre}
MOOD: {mood}
STYLE: {style}
TARGET DURATION: {target_duration_minutes} minutes ({scene_count} scenes)

Extract and structure:
1. All characters mentioned (names, roles, descriptions, relationships)
2. All scenes/events (what happens, when, where)
3. All dialogue (who says what, with what emotion)
4. Visual descriptions (settings, environments, actions)
5. Pacing (fast/slow/medium)
6. Overall mood and tone

Return ONLY valid JSON with this exact structure:
{{
  "title": "Story title",
  "fullNarrative": "Complete story summary (2-3 paragraphs)",
  "characters": [
    {{
      "id": "char_1",
      "name": "Character Name",
      "gender": "male/female/other",
      "ageGroup": "child/teen/adult/elder",
      "role": "Character role",
      "description": "Detailed description",
      "voiceType": "deep_male/soft_female/neutral"
    }}
  ],
  "scenes": [
    {{
      "sceneNumber": 1,
      "title": "Scene title",
      "description": "What happens in this scene",
      "cinematicPrompt": "Detailed visual: camera angle, lighting, composition, environment",
      "cameraAngle": "wide/medium/close-up/extreme-close-up/dutch-angle/aerial",
      "lighting": "natural/golden-hour/dramatic/low-key/high-key",
      "mood": "melancholic/hopeful/tense/peaceful",
      "duration": 10,
      "dialogue": [
        {{
          "characterId": "char_1",
          "characterName": "Name",
          "text": "Dialogue text",
          "emotion": "sad/happy/angry/neutral"
        }}
      ],
      "narration": "Optional narration text"
    }}
  ],
  "detectedMood": "mood",
  "detectedPacing": "slow/medium/fast",
  "detectedGenre": "genre"
}}

Make sure:
- Each character appears consistently throughout
- Scenes flow naturally
- Dialogue matches character voices
- Visual descriptions are cinematic and detailed
- Total scenes: approximately {scene_count}"""

        # Use AI provider to interpret
        if hasattr(self.ai_provider, 'generate_story'):
            result = await self.ai_provider.generate_story(
                topic=prompt,
                genre=genre,
                length="long",
                additional_context=interpretation_prompt
            )
            return result
        else:
            # Fallback
            return await self._interpret_rule_based(prompt, genre, mood, style, target_duration_minutes)

    async def _interpret_rule_based(
        self, prompt: str, genre: str, mood: str, style: str, target_duration_minutes: int
    ) -> Dict:
        """Rule-based interpretation (fallback)"""
        # Extract characters from prompt
        characters = self._extract_characters(prompt)
        
        # Extract scenes
        scenes = self._extract_scenes(prompt, characters, target_duration_minutes)
        
        # Detect mood and pacing
        detected_mood = self._detect_mood(prompt, mood)
        detected_pacing = self._detect_pacing(prompt)
        
        return {
            "title": self._extract_title(prompt),
            "fullNarrative": prompt[:500] + "..." if len(prompt) > 500 else prompt,
            "characters": characters,
            "scenes": scenes,
            "detectedMood": detected_mood,
            "detectedPacing": detected_pacing,
            "detectedGenre": genre
        }

    def _extract_characters(self, prompt: str) -> List[Dict]:
        """Extract character information from prompt"""
        characters = []
        
        # Look for character names (capitalized words that appear multiple times)
        words = re.findall(r'\b[A-Z][a-z]+\b', prompt)
        character_names = {}
        for word in words:
            if word not in ["The", "A", "An", "This", "That", "He", "She", "It"]:
                character_names[word] = character_names.get(word, 0) + 1
        
        # Get top character names
        top_names = sorted(character_names.items(), key=lambda x: x[1], reverse=True)[:5]
        
        for idx, (name, count) in enumerate(top_names):
            if count >= 2:  # Appears at least twice
                characters.append({
                    "id": f"char_{idx + 1}",
                    "name": name,
                    "gender": self._guess_gender(name),
                    "ageGroup": "adult",
                    "role": self._extract_role(name, prompt),
                    "description": f"{name} is a character in the story",
                    "voiceType": "neutral"
                })
        
        # If no characters found, create default ones
        if not characters:
            characters = [
                {
                    "id": "char_1",
                    "name": "Protagonist",
                    "gender": "male",
                    "ageGroup": "adult",
                    "role": "Main Character",
                    "description": "The main character",
                    "voiceType": "neutral"
                }
            ]
        
        return characters

    def _extract_scenes(self, prompt: str, characters: List[Dict], target_duration_minutes: int) -> List[Dict]:
        """Extract scenes from prompt"""
        seconds_per_scene = 10
        total_seconds = target_duration_minutes * 60
        scene_count = max(150, min(200, int(total_seconds / seconds_per_scene)))
        
        scenes = []
        
        # Split prompt into sentences
        sentences = re.split(r'[.!?]+', prompt)
        sentences = [s.strip() for s in sentences if s.strip()]
        
        # Create scenes from sentences
        sentences_per_scene = max(1, len(sentences) // scene_count)
        
        for i in range(scene_count):
            start_idx = i * sentences_per_scene
            end_idx = min(start_idx + sentences_per_scene, len(sentences))
            
            if start_idx < len(sentences):
                scene_text = " ".join(sentences[start_idx:end_idx])
                
                # Extract dialogue
                dialogue = self._extract_dialogue(scene_text, characters)
                
                scenes.append({
                    "sceneNumber": i + 1,
                    "title": f"Scene {i + 1}",
                    "description": scene_text[:200],
                    "cinematicPrompt": f"Cinematic {style} scene: {scene_text[:100]}",
                    "cameraAngle": self._get_camera_angle(i),
                    "lighting": self._get_lighting(i, scene_text),
                    "mood": self._detect_mood(scene_text),
                    "duration": 10,
                    "dialogue": dialogue,
                    "narration": None
                })
        
        return scenes

    def _extract_dialogue(self, text: str, characters: List[Dict]) -> List[Dict]:
        """Extract dialogue from text"""
        dialogue = []
        
        # Look for quoted text
        quotes = re.findall(r'"([^"]+)"', text)
        for quote in quotes[:3]:  # Limit to 3 dialogues per scene
            if characters:
                char = characters[0]  # Assign to first character
                dialogue.append({
                    "characterId": char["id"],
                    "characterName": char["name"],
                    "text": quote,
                    "emotion": "neutral"
                })
        
        return dialogue

    def _extract_title(self, prompt: str) -> str:
        """Extract or generate title"""
        # Use first sentence or first 50 chars
        first_sentence = prompt.split('.')[0]
        if len(first_sentence) > 50:
            return first_sentence[:47] + "..."
        return first_sentence or "Untitled Story"

    def _guess_gender(self, name: str) -> str:
        """Guess gender from name (simple heuristic)"""
        # This is a placeholder - in production, use a name database
        female_endings = ["a", "ia", "elle", "ette"]
        if any(name.lower().endswith(ending) for ending in female_endings):
            return "female"
        return "male"

    def _extract_role(self, name: str, prompt: str) -> str:
        """Extract character role from prompt"""
        # Look for role indicators near the name
        name_pos = prompt.lower().find(name.lower())
        if name_pos != -1:
            context = prompt[max(0, name_pos - 50):name_pos + 50]
            # Common roles
            roles = ["farmer", "detective", "teacher", "doctor", "student", "worker"]
            for role in roles:
                if role in context.lower():
                    return role.title()
        return "Character"

    def _detect_mood(self, text: str, default: str = "neutral") -> str:
        """Detect mood from text"""
        mood_keywords = {
            "melancholic": ["sad", "lonely", "depressed", "sorrow"],
            "hopeful": ["hope", "dream", "future", "bright"],
            "tense": ["fear", "anxious", "worried", "nervous"],
            "peaceful": ["calm", "quiet", "peace", "serene"]
        }
        
        text_lower = text.lower()
        for mood, keywords in mood_keywords.items():
            if any(keyword in text_lower for keyword in keywords):
                return mood
        
        return default

    def _detect_pacing(self, text: str) -> str:
        """Detect pacing from text"""
        # Count action words
        action_words = ["run", "rush", "quick", "fast", "sudden", "immediately"]
        slow_words = ["slow", "gradual", "calm", "peaceful", "gentle"]
        
        text_lower = text.lower()
        action_count = sum(1 for word in action_words if word in text_lower)
        slow_count = sum(1 for word in slow_words if word in text_lower)
        
        if action_count > slow_count:
            return "fast"
        elif slow_count > action_count:
            return "slow"
        return "medium"

    def _get_camera_angle(self, scene_num: int) -> str:
        """Get camera angle for scene"""
        angles = ["wide", "medium", "close-up", "extreme-close-up", "dutch-angle"]
        return angles[scene_num % len(angles)]

    def _get_lighting(self, scene_num: int, text: str) -> str:
        """Get lighting for scene"""
        text_lower = text.lower()
        if "sunset" in text_lower or "sunrise" in text_lower:
            return "golden-hour"
        elif "dark" in text_lower or "night" in text_lower:
            return "low-key"
        elif "bright" in text_lower or "day" in text_lower:
            return "high-key"
        return "natural"
