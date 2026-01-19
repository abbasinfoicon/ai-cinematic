"""
Flow-Style Video Pipeline
Text → Interpretation → Character Lock → Video Generation → Preview
"""

import os
import asyncio
from typing import Dict, Optional
from datetime import datetime

from services.prompt_interpreter import PromptInterpreter
from services.character_identity_lock import CharacterIdentityLock
from services.cinematic_video_engine import CinematicVideoEngine
from services.background_jobs import job_manager


class FlowVideoPipeline:
    """
    Main pipeline for Flow-style video generation.
    Handles the complete flow: prompt → interpretation → generation → preview
    """

    def __init__(self):
        self.interpreter = PromptInterpreter()
        self.identity_lock = CharacterIdentityLock()
        self.video_engine = CinematicVideoEngine()

    async def process_prompt(
        self,
        prompt: str,
        genre: str = "cinematic",
        mood: str = "neutral",
        style: str = "cinematic",
        target_duration_minutes: int = 20,
        project_id: str = None
    ) -> Dict:
        """
        Process user prompt through complete Flow pipeline.
        
        Steps:
        1. Interpret prompt → structured JSON
        2. Lock character identities
        3. Generate video
        4. Return preview-ready project
        """
        if not project_id:
            import uuid
            project_id = str(uuid.uuid4())

        # Step 1: Interpret prompt (invisible to user, like Flow)
        print("🔍 Interpreting prompt...")
        interpreted = await self.interpreter.interpret_prompt(
            prompt=prompt,
            genre=genre,
            mood=mood,
            style=style,
            target_duration_minutes=target_duration_minutes
        )

        # Step 2: Lock character identities (automatic, like Flow)
        print("🔒 Locking character identities...")
        locked_characters = await self.identity_lock.ensure_all_characters_locked(
            interpreted.get("characters", [])
        )

        # Verify consistency
        for char in locked_characters:
            is_consistent = await self.identity_lock.verify_consistency(char["id"])
            if not is_consistent:
                print(f"⚠️ Warning: Character {char['name']} consistency check failed")

        # Step 3: Save interpreted story
        from services.story_storage import StoryStorage
        story_storage = StoryStorage()
        
        story_data = {
            "id": project_id,
            "title": interpreted.get("title", "Untitled"),
            "topic": prompt[:100],
            "genre": genre,
            "scenes": interpreted.get("scenes", []),
            "characters": [char["id"] for char in locked_characters],
            "createdAt": datetime.now().isoformat(),
            "updatedAt": datetime.now().isoformat(),
        }
        
        story_id = await story_storage.save_story(story_data)

        # Step 4: Start video generation (background)
        print("🎬 Starting video generation...")
        await self.video_engine.start_cinematic_render(
            project_id=project_id,
            topic=prompt,
            genre=genre,
            target_duration_minutes=target_duration_minutes,
            additional_context=f"Mood: {mood}, Style: {style}"
        )

        return {
            "projectId": project_id,
            "storyId": story_id,
            "status": "generating",
            "interpreted": {
                "title": interpreted.get("title"),
                "characters": locked_characters,
                "sceneCount": len(interpreted.get("scenes", [])),
                "mood": interpreted.get("detectedMood"),
                "pacing": interpreted.get("detectedPacing"),
            }
        }

    async def refine_video(
        self,
        project_id: str,
        changes: Dict
    ) -> Dict:
        """
        Refine existing video (like Flow's refine step).
        
        Changes can include:
        - Text edits
        - Mood changes
        - Pacing adjustments
        - Scene edits
        """
        # Get existing project
        from services.project_manager import ProjectManager
        pm = ProjectManager()
        project = await pm.get_project(project_id)
        
        if not project:
            raise ValueError(f"Project {project_id} not found")

        # Get story
        from services.story_storage import StoryStorage
        story_storage = StoryStorage()
        story = await story_storage.get_story(project.get("storyId"))

        # Apply changes
        if "text" in changes:
            # Re-interpret with new text
            new_interpreted = await self.interpreter.interpret_prompt(
                prompt=changes["text"],
                genre=changes.get("genre", story.get("genre", "cinematic")),
                mood=changes.get("mood", "neutral"),
                style=changes.get("style", "cinematic"),
                target_duration_minutes=changes.get("duration", 20)
            )
            
            # Update story
            story["scenes"] = new_interpreted.get("scenes", [])
            await story_storage.save_story(story)

        # Re-generate video with changes
        await self.video_engine.start_cinematic_render(
            project_id=project_id,
            topic=changes.get("text", story.get("topic", "")),
            genre=changes.get("genre", story.get("genre", "cinematic")),
            target_duration_minutes=changes.get("duration", 20),
            additional_context=f"Mood: {changes.get('mood', 'neutral')}, Style: {changes.get('style', 'cinematic')}"
        )

        return {
            "projectId": project_id,
            "status": "refining",
            "message": "Video is being regenerated with your changes"
        }
