"""
Cinematic Video Engine - Handles long-form video generation (10-40 minutes)
Processes 150-200 scenes, merges clips, adds narration and music
"""

import os
import asyncio
from typing import Dict, List, Optional
from datetime import datetime
from urllib.parse import urlparse

from utils.ffmpeg import FFmpegProcessor
from services.voice_engine import VoiceEngine
from services.character_registry import CharacterRegistry
from services.image_generator import ImageGenerator
from services.audio_mixer import AudioMixer
from services.cinematic_story_engine import CinematicStoryEngine


class CinematicVideoEngine:
    """
    Manages long-form cinematic video rendering (10-40 minutes).
    Processes scenes in batches, merges clips, adds narration and music.
    """

    def __init__(self):
        self.ffmpeg = FFmpegProcessor()
        self.voice_engine = VoiceEngine()
        self.character_registry = CharacterRegistry()
        self.image_generator = ImageGenerator()
        self.audio_mixer = AudioMixer()
        self.story_engine = CinematicStoryEngine()

    async def start_cinematic_render(
        self, project_id: str, topic: str, genre: str, 
        target_duration_minutes: int = 30, additional_context: Optional[str] = None
    ) -> str:
        """
        Start cinematic video rendering process.
        
        Args:
            project_id: Project ID
            topic: Story topic
            genre: Story genre
            target_duration_minutes: Target video length (10-40 minutes)
            additional_context: Additional story context
            
        Returns:
            Task ID for tracking progress
        """
        task_id = f"cinematic_render_{project_id}"
        
        # Start background render task
        asyncio.create_task(self._render_cinematic_video(
            task_id, project_id, topic, genre, target_duration_minutes, additional_context
        ))
        
        return task_id

    async def _render_cinematic_video(
        self, task_id: str, project_id: str, topic: str, genre: str,
        target_duration_minutes: int, additional_context: Optional[str]
    ):
        """Background task to render full cinematic video"""
        try:
            print(f"Starting cinematic render for project {project_id}")
            
            # Step 1: Generate full narrative with 150-200 scenes
            await self._update_progress(task_id, 5, "Generating full narrative...")
            story_data = await self.story_engine.generate_full_narrative(
                topic=topic,
                genre=genre,
                target_duration_minutes=target_duration_minutes,
                additional_context=additional_context
            )
            
            scene_count = len(story_data.get("scenes", []))
            print(f"Generated story with {scene_count} scenes")
            
            # Save story to storage
            from services.story_storage import StoryStorage
            story_storage = StoryStorage()
            story_id = await story_storage.save_story(story_data)
            
            # Step 2: Lock character identities (CRITICAL - ensures consistency)
            await self._update_progress(task_id, 10, "Locking character identities...")
            from services.character_identity_lock import CharacterIdentityLock
            identity_lock = CharacterIdentityLock()
            
            # Lock all characters to ensure consistency
            character_list = []
            for char_data in story_data.get("characters", []):
                if isinstance(char_data, dict):
                    character_list.append(char_data)
                else:
                    # If it's just an ID, get from registry
                    from services.character_registry import CharacterRegistry
                    registry = CharacterRegistry()
                    char = await registry.get_character(char_data)
                    if char:
                        character_list.append(char)
            
            locked_characters = await identity_lock.ensure_all_characters_locked(character_list)
            print(f"Locked {len(locked_characters)} characters for consistency")
            
            # Step 3: Generate voices for dialogues (batch)
            await self._update_progress(task_id, 20, "Generating voices...")
            dialogue_audio_files = await self._generate_dialogue_voices(story_data)
            
            # Step 4: Generate narration audio
            await self._update_progress(task_id, 30, "Generating narration...")
            narration_audio = await self._generate_narration_audio(story_data)
            
            # Step 5: Create scene videos in batches
            await self._update_progress(task_id, 40, "Creating scene videos...")
            scene_videos = await self._create_scene_videos_batch(story_data)
            
            # Step 6: Combine scene videos
            await self._update_progress(task_id, 70, "Combining scenes...")
            combined_video = await self._combine_scenes(scene_videos)
            
            # Step 7: Mix audio (narration + dialogue + background music)
            await self._update_progress(task_id, 85, "Mixing audio...")
            final_audio = await self._mix_all_audio(
                narration_audio, dialogue_audio_files, story_data
            )
            
            # Step 8: Sync audio with video
            await self._update_progress(task_id, 90, "Syncing audio with video...")
            video_with_audio = await self._sync_audio_video(combined_video, final_audio)
            
            # Step 9: Finalize (1080p, YouTube-ready)
            await self._update_progress(task_id, 95, "Finalizing video...")
            final_video = await self._finalize_video(video_with_audio, project_id)
            
            # Update project
            await self._update_project(project_id, final_video, story_id)
            
            await self._update_progress(task_id, 100, "Completed!")
            print(f"Cinematic render completed for project {project_id}")
            
        except Exception as e:
            import traceback
            error_msg = str(e)
            traceback.print_exc()
            print(f"Cinematic render failed: {error_msg}")
            await self._mark_failed(task_id, project_id, error_msg)

    async def _prepare_characters(self, characters: List[Dict]):
        """Prepare character images (auto-generate if missing)"""
        for char_data in characters:
            char_id = char_data.get("id")
            character = await self.character_registry.get_character(char_id)
            
            if not character or not character.get("referenceImageUrl"):
                # Auto-generate character image
                img_path = await self.image_generator.generate_character_image(
                    character_id=char_id,
                    name=char_data.get("name", f"Character {char_id}"),
                    gender=char_data.get("gender", "male"),
                    age_group=char_data.get("ageGroup", "adult"),
                    role=char_data.get("role", "Character")
                )
                
                # Create/update character record
                if not character:
                    character = {
                        "id": char_id,
                        "name": char_data.get("name"),
                        "gender": char_data.get("gender"),
                        "ageGroup": char_data.get("ageGroup"),
                        "role": char_data.get("role"),
                        "voiceType": "neutral",
                        "locked": False,
                    }
                
                character["referenceImageUrl"] = f"http://localhost:8000/media/characters/{char_id}.jpg"
                await self.character_registry.save_character(character)

    async def _generate_dialogue_voices(self, story_data: Dict) -> List[str]:
        """Generate voice audio for all dialogues"""
        audio_files = []
        scenes = story_data.get("scenes", [])
        
        for scene_idx, scene in enumerate(scenes):
            for dialogue in scene.get("dialogue", []):
                character = await self.character_registry.get_character(dialogue["characterId"])
                voice_type = character.get("voiceType") if character else None
                
                audio_path = await self.voice_engine.generate_voice(
                    dialogue["characterId"],
                    dialogue["text"],
                    dialogue.get("emotion"),
                    voice_type
                )
                audio_files.append({
                    "path": audio_path,
                    "scene": scene_idx + 1,
                    "start_time": scene.get("startTime", 0)  # Will be calculated
                })
        
        return audio_files

    async def _generate_narration_audio(self, story_data: Dict) -> Optional[str]:
        """Generate narration audio for scenes with narration"""
        narration_segments = []
        scenes = story_data.get("scenes", [])
        
        for scene in scenes:
            if scene.get("narration"):
                # Generate narration voice (use narrator character or default)
                audio_path = await self.voice_engine.generate_voice(
                    "narrator",
                    scene["narration"],
                    "neutral",
                    "narrator"
                )
                narration_segments.append(audio_path)
        
        if not narration_segments:
            return None
        
        # Combine narration segments
        output_path = f"media/audio/narration_{story_data.get('id', 'story')}.wav"
        combined = await self.audio_mixer.combine_narration_segments(
            narration_segments, output_path
        )
        return combined

    async def _create_scene_videos_batch(self, story_data: Dict) -> List[str]:
        """Create scene videos in batches (for 150-200 scenes)"""
        scenes = story_data.get("scenes", [])
        scene_videos = []
        
        # Get character reference images
        character_images = {}
        for char_id in story_data.get("characters", []):
            character = await self.character_registry.get_character(char_id)
            if character and character.get("referenceImageUrl"):
                img_url = character["referenceImageUrl"]
                if img_url.startswith("http"):
                    parsed = urlparse(img_url)
                    img_path = parsed.path.lstrip("/")
                else:
                    img_path = img_url
                
                abs_path = os.path.abspath(img_path) if not os.path.isabs(img_path) else img_path
                if os.path.exists(abs_path):
                    character_images[char_id] = abs_path
        
        # Use first available image as reference
        reference_image = list(character_images.values())[0] if character_images else None
        
        if not reference_image:
            # Create placeholder
            placeholder_path = os.path.join(os.getcwd(), "media", "images", "placeholder.jpg")
            os.makedirs(os.path.dirname(placeholder_path), exist_ok=True)
            from PIL import Image
            img = Image.new("RGB", (1920, 1080), color=(50, 50, 50))
            img.save(placeholder_path)
            reference_image = placeholder_path
        
        # Create videos for each scene
        batch_size = 20
        for batch_start in range(0, len(scenes), batch_size):
            batch_end = min(batch_start + batch_size, len(scenes))
            batch_scenes = scenes[batch_start:batch_end]
            
            for scene in batch_scenes:
                try:
                    duration = scene.get("duration", 10)
                    camera_movement = scene.get("cameraAngle", "medium")
                    
                    scene_video = await self.ffmpeg.create_scene_video(
                        reference_image,
                        camera_movement,
                        duration=duration
                    )
                    scene_videos.append(scene_video)
                except Exception as e:
                    print(f"Failed to create scene {scene.get('sceneNumber')} video: {e}")
                    continue
            
            progress = (batch_end / len(scenes)) * 100
            print(f"Scene video creation: {progress:.1f}% ({batch_end}/{len(scenes)})")
        
        return scene_videos

    async def _combine_scenes(self, scene_videos: List[str]) -> str:
        """Combine all scene videos into one"""
        output_path = "media/videos/combined_cinematic.mp4"
        
        # Filter valid videos
        valid_videos = [
            v for v in scene_videos 
            if os.path.exists(v) and os.path.getsize(v) > 0
        ]
        
        if not valid_videos:
            raise ValueError("No valid scene videos to combine")
        
        await self.ffmpeg.concat_videos(valid_videos, output_path)
        return output_path

    async def _mix_all_audio(
        self, narration_audio: Optional[str], dialogue_audio_files: List[Dict], story_data: Dict
    ) -> str:
        """Mix narration, dialogue, and background music"""
        output_path = "media/audio/final_mixed_audio.wav"
        
        # Combine dialogue audio files first
        dialogue_paths = [d["path"] for d in dialogue_audio_files if os.path.exists(d["path"])]
        
        if narration_audio and os.path.exists(narration_audio):
            # Mix narration with dialogue
            mixed = await self.audio_mixer.mix_audio(
                voice_audio_path=narration_audio,
                background_music_path=None,  # Can add background music here
                output_path=output_path,
                voice_volume=1.0,
                music_volume=0.0
            )
        elif dialogue_paths:
            # Combine dialogue segments
            combined_dialogue = await self.audio_mixer.combine_narration_segments(
                dialogue_paths, output_path.replace(".wav", "_dialogue.wav")
            )
            return combined_dialogue
        else:
            # No audio, return empty
            return output_path
        
        return output_path

    async def _sync_audio_video(self, video_path: str, audio_path: str) -> str:
        """Sync audio with video"""
        output_path = "media/videos/with_audio_cinematic.mp4"
        
        if not os.path.exists(audio_path) or os.path.getsize(audio_path) == 0:
            # No audio, return video as-is
            return video_path
        
        await self.ffmpeg.add_audio_to_video(video_path, [audio_path], output_path)
        return output_path

    async def _finalize_video(self, video_path: str, project_id: str) -> str:
        """Finalize video: 1080p, YouTube-ready"""
        output_path = f"media/videos/{project_id}_cinematic_final.mp4"
        await self.ffmpeg.finalize_video(video_path, output_path)
        return output_path

    async def _update_progress(self, task_id: str, progress: int, status: str):
        """Update render progress"""
        from services.project_manager import ProjectManager
        pm = ProjectManager()
        
        # Extract project_id from task_id
        project_id = task_id.replace("cinematic_render_", "")
        
        project = await pm.get_project(project_id)
        if project:
            project["renderProgress"] = progress
            project["status"] = "rendering"
            project["statusMessage"] = status
            project["updatedAt"] = datetime.now().isoformat()
            await pm.save_project(project)

    async def _update_project(self, project_id: str, video_url: str, story_id: str):
        """Update project with final video"""
        from services.project_manager import ProjectManager
        pm = ProjectManager()
        
        project = await pm.get_project(project_id)
        if project:
            if video_url.startswith("media/"):
                video_url = f"http://localhost:8000/{video_url}"
            elif not video_url.startswith("http"):
                video_url = f"http://localhost:8000/media/videos/{os.path.basename(video_url)}"
            
            project["videoUrl"] = video_url
            project["storyId"] = story_id
            project["status"] = "completed"
            project["renderProgress"] = 100
            project["updatedAt"] = datetime.now().isoformat()
            await pm.save_project(project)

    async def _mark_failed(self, task_id: str, project_id: str, error: str):
        """Mark render as failed"""
        from services.project_manager import ProjectManager
        pm = ProjectManager()
        
        project = await pm.get_project(project_id)
        if project:
            project["status"] = "failed"
            project["error"] = error
            project["updatedAt"] = datetime.now().isoformat()
            await pm.save_project(project)
