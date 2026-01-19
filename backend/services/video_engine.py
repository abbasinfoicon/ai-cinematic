"""
Video Rendering Engine using FFmpeg
Creates cinematic videos from character images and audio.
"""

import os
import asyncio
from typing import Dict, Optional
import json
from datetime import datetime
from urllib.parse import urlparse

from utils.ffmpeg import FFmpegProcessor
from services.voice_engine import VoiceEngine
from services.character_registry import CharacterRegistry
from services.image_generator import ImageGenerator

# Background task storage
render_tasks: Dict[str, Dict] = {}


class VideoEngine:
    """
    Manages video rendering pipeline.
    Uses master reference images (no regeneration per scene).
    Creates motion through zoom, pan, lighting effects.
    """

    def __init__(self):
        self.ffmpeg = FFmpegProcessor()
        self.voice_engine = VoiceEngine()
        self.character_registry = CharacterRegistry()
        self.image_generator = ImageGenerator()

    async def start_render(self, project_id: str, story_id: str) -> str:
        """
        Start video rendering process.
        Returns task ID for tracking progress.
        """
        task_id = f"render_{project_id}"

        # Store task info
        render_tasks[task_id] = {
            "project_id": project_id,
            "story_id": story_id,
            "status": "rendering",
            "progress": 0,
        }

        # Start background render task
        asyncio.create_task(self._render_video(task_id, project_id, story_id))

        return task_id

    async def _render_video(self, task_id: str, project_id: str, story_id: str):
        """Background task to render video"""
        try:
            print(f"Starting render for project {project_id}, story {story_id}")
            
            # Load story data
            await self._update_progress(task_id, 5, "Loading story data...")
            story_data = await self._load_story(story_id)
            print(f"Loaded story with {len(story_data.get('scenes', []))} scenes")

            # Step 1: Generate voices for all dialogues
            await self._update_progress(task_id, 10, "Generating voices...")
            print("Generating voices...")
            audio_files = await self._generate_all_voices(story_data)
            print(f"Generated {len(audio_files)} audio files")

            # Step 2: Create scene videos from reference images
            await self._update_progress(task_id, 30, "Creating scene videos...")
            print("Creating scene videos...")
            scene_videos = await self._create_scene_videos(story_data)
            print(f"Created {len(scene_videos)} scene videos")

            # Step 3: Combine scene videos
            await self._update_progress(task_id, 60, "Combining scenes...")
            print("Combining scenes...")
            combined_video = await self._combine_scenes(scene_videos)
            print(f"Combined video: {combined_video}")

            # Step 4: Sync audio with video
            await self._update_progress(task_id, 80, "Syncing audio...")
            print("Syncing audio...")
            final_video = await self._sync_audio_video(combined_video, audio_files)
            print(f"Audio synced: {final_video}")

            # Step 5: Final processing (1080p, YouTube-ready)
            await self._update_progress(task_id, 90, "Final processing...")
            print("Finalizing video...")
            output_path = await self._finalize_video(final_video, project_id)
            print(f"Final video: {output_path}")
            
            # Verify the file was created
            if not os.path.exists(output_path):
                raise FileNotFoundError(f"Final video file was not created: {output_path}")
            
            file_size = os.path.getsize(output_path)
            print(f"Video file created: {output_path} ({file_size} bytes)")
            
            if file_size == 0:
                raise ValueError(f"Video file is empty: {output_path}")

            # Update task status
            render_tasks[task_id]["status"] = "completed"
            render_tasks[task_id]["progress"] = 100
            render_tasks[task_id]["video_url"] = output_path

            # Update project
            await self._update_project(project_id, output_path)
            print(f"Render completed for project {project_id}")

        except Exception as e:
            import traceback
            error_msg = str(e)
            traceback.print_exc()
            print(f"Render failed for project {project_id}: {error_msg}")
            render_tasks[task_id]["status"] = "failed"
            render_tasks[task_id]["error"] = error_msg
            
            # Update project status to failed
            from services.project_manager import ProjectManager
            pm = ProjectManager()
            project = await pm.get_project(project_id)
            if project:
                project["status"] = "failed"
                project["updatedAt"] = datetime.now().isoformat()
                await pm.save_project(project)

    async def _load_story(self, story_id: str) -> Dict:
        """Load story data from storage"""
        from services.story_storage import StoryStorage

        story_storage = StoryStorage()
        story = await story_storage.get_story(story_id)
        if not story:
            raise ValueError(f"Story {story_id} not found")
        return story

    async def _generate_all_voices(self, story_data: Dict) -> list:
        """Generate voice audio for all dialogues"""
        audio_files = []
        for scene in story_data.get("scenes", []):
            for dialogue in scene.get("dialogue", []):
                # Get character voice type
                character = await self.character_registry.get_character(dialogue["characterId"])
                voice_type = character.get("voiceType") if character else None
                
                audio_path = await self.voice_engine.generate_voice(
                    dialogue["characterId"],
                    dialogue["text"],
                    dialogue.get("emotion"),
                    voice_type,
                )
                audio_files.append(audio_path)
        return audio_files

    async def _create_scene_videos(self, story_data: Dict) -> list:
        """
        Create video clips for each scene using master reference images.
        Uses zoom, pan, lighting effects - NO image regeneration.
        """
        scene_videos = []

        # Get character reference images once, auto-generate if missing
        character_images = []
        print(f"Looking for character images. Current working directory: {os.getcwd()}")
        print(f"Story characters: {story_data.get('characters', [])}")
        
        for char_id in story_data.get("characters", []):
            character = await self.character_registry.get_character(char_id)
            print(f"Character {char_id}: {character.get('name') if character else 'NOT FOUND'}")
            
            img_path = None
            
            # If character exists and has image URL, try to find it
            if character and character.get("referenceImageUrl"):
                # Convert URL to file path
                img_url = character["referenceImageUrl"]
                print(f"  Image URL: {img_url}")
                
                # If it's a full URL, extract the path
                if img_url.startswith("http://") or img_url.startswith("https://"):
                    parsed = urlparse(img_url)
                    img_path = parsed.path.lstrip("/")
                    print(f"  Extracted path from URL: {img_path}")
                else:
                    img_path = img_url
                
                # Try multiple possible locations
                possible_paths = [
                    os.path.join(os.getcwd(), img_path),
                    img_path,
                    os.path.join(os.getcwd(), "media", "characters", f"{char_id}.jpg"),
                ]
                
                for test_path in possible_paths:
                    abs_test = os.path.abspath(test_path) if not os.path.isabs(test_path) else test_path
                    if os.path.exists(abs_test) and os.path.getsize(abs_test) > 0:
                        img_path = abs_test
                        print(f"  ✓ Found character image: {img_path}")
                        break
            
            # If no image found, auto-generate one
            if not img_path or not os.path.exists(img_path):
                print(f"  ⚠ Character image not found, auto-generating for {char_id}...")
                
                # Get character info for generation
                if character:
                    name = character.get("name", f"Character {char_id}")
                    gender = character.get("gender", "male")
                    age_group = character.get("ageGroup", "adult")
                    role = character.get("role", "Character")
                else:
                    # Use default values if character doesn't exist
                    name = f"Character {char_id}"
                    gender = "male"
                    age_group = "adult"
                    role = "Character"
                
                # Generate character image
                try:
                    img_path = await self.image_generator.generate_character_image(
                        character_id=char_id,
                        name=name,
                        gender=gender,
                        age_group=age_group,
                        role=role,
                        description=description if 'description' in locals() else None,
                    )
                    
                    # Create or update character record
                    if not character:
                        character = {
                            "id": char_id,
                            "name": name,
                            "gender": gender,
                            "ageGroup": age_group,
                            "role": role,
                            "voiceType": "neutral",
                            "locked": False,
                        }
                    
                    # Update character with image URL
                    image_url = f"http://localhost:8000/media/characters/{char_id}.jpg"
                    character["referenceImageUrl"] = image_url
                    await self.character_registry.save_character(character)
                    
                    print(f"  ✓ Auto-generated character image: {img_path}")
                except Exception as e:
                    print(f"  ✗ Failed to generate character image: {e}")
                    continue
            
            if img_path and os.path.exists(img_path):
                character_images.append(img_path)

        # If no character images, create a placeholder image
        if not character_images:
            print("Warning: No character images found. Creating placeholder...")
            # Create a simple placeholder image
            placeholder_path = os.path.join(os.getcwd(), "media", "images", "placeholder.jpg")
            os.makedirs(os.path.dirname(placeholder_path), exist_ok=True)
            
            try:
                from PIL import Image
                # Create a simple colored placeholder
                img = Image.new("RGB", (1920, 1080), color=(50, 50, 50))
                img.save(placeholder_path)
                character_images = [placeholder_path]
                print(f"Created placeholder image at {placeholder_path}")
            except Exception as e:
                print(f"Failed to create placeholder: {e}")
                # Use a default path that might exist
                character_images = [os.path.join(os.getcwd(), "media", "images", "default.jpg")]

        # Use first available image
        reference_image = character_images[0] if character_images else None
        
        if not reference_image or not os.path.exists(reference_image):
            raise ValueError(f"Reference image not found: {reference_image}")

        print(f"Using reference image: {reference_image}")

        # Create scene videos for each scene
        for idx, scene in enumerate(story_data.get("scenes", [])):
            try:
                scene_video = await self.ffmpeg.create_scene_video(
                    reference_image,
                    scene.get("cameraMovement", "static"),
                    duration=5,  # 5 seconds per scene
                )
                scene_videos.append(scene_video)
                print(f"Created scene {idx + 1} video: {scene_video}")
            except Exception as e:
                print(f"Failed to create scene {idx + 1} video: {e}")
                # Continue with other scenes
                continue

        if not scene_videos:
            raise ValueError("No scene videos were created")

        return scene_videos

    async def _combine_scenes(self, scene_videos: list) -> str:
        """Combine all scene videos into one"""
        output_path = "media/videos/combined.mp4"
        
        # Filter out non-existent videos
        valid_scene_videos = []
        for scene_video in scene_videos:
            abs_path = os.path.abspath(scene_video) if not os.path.isabs(scene_video) else scene_video
            if os.path.exists(abs_path):
                file_size = os.path.getsize(abs_path)
                if file_size > 0:
                    valid_scene_videos.append(scene_video)
                    print(f"Valid scene video: {scene_video} ({file_size} bytes)")
                else:
                    print(f"Warning: Scene video is empty: {scene_video}")
            else:
                print(f"Warning: Scene video not found: {scene_video}")
        
        if not valid_scene_videos:
            raise ValueError("No valid scene videos to combine")
        
        await self.ffmpeg.concat_videos(valid_scene_videos, output_path)
        return output_path

    async def _sync_audio_video(self, video_path: str, audio_files: list) -> str:
        """Sync audio with video"""
        # Check if video exists and is valid
        abs_video_path = os.path.abspath(video_path) if not os.path.isabs(video_path) else video_path
        if not os.path.exists(abs_video_path):
            raise FileNotFoundError(f"Video file not found: {abs_video_path}")
        
        file_size = os.path.getsize(abs_video_path)
        if file_size == 0:
            raise ValueError(f"Video file is empty: {abs_video_path}")
        
        print(f"Syncing audio with video: {abs_video_path} ({file_size} bytes)")
        
        output_path = "media/videos/with_audio.mp4"
        
        # Filter valid audio files
        valid_audio_files = [af for af in audio_files if os.path.exists(af) and os.path.getsize(af) > 0]
        if not valid_audio_files:
            print("Warning: No valid audio files, creating video without audio")
            # Copy video without audio
            import shutil
            abs_output = os.path.abspath(output_path)
            os.makedirs(os.path.dirname(abs_output), exist_ok=True)
            shutil.copy2(abs_video_path, abs_output)
            return output_path
        
        await self.ffmpeg.add_audio_to_video(video_path, valid_audio_files, output_path)
        return output_path

    async def _finalize_video(self, video_path: str, project_id: str) -> str:
        """Finalize video: 1080p, YouTube-ready format"""
        output_path = f"media/videos/{project_id}_final.mp4"
        await self.ffmpeg.finalize_video(video_path, output_path)
        return output_path

    async def _update_progress(self, task_id: str, progress: int, status: str):
        """Update render progress"""
        if task_id in render_tasks:
            render_tasks[task_id]["progress"] = progress
            render_tasks[task_id]["status_message"] = status
            
            # Sync progress to project database
            project_id = render_tasks[task_id].get("project_id")
            if project_id:
                from services.project_manager import ProjectManager
                pm = ProjectManager()
                project = await pm.get_project(project_id)
                if project:
                    project["renderProgress"] = progress
                    project["status"] = "rendering"
                    project["updatedAt"] = datetime.now().isoformat()
                    await pm.save_project(project)

    async def _update_project(self, project_id: str, video_url: str):
        """Update project with final video URL"""
        from services.project_manager import ProjectManager

        pm = ProjectManager()
        project = await pm.get_project(project_id)
        if project:
            # Convert relative path to full URL for frontend access
            if video_url.startswith("media/"):
                # Make it a full URL pointing to the backend
                video_url = f"http://localhost:8000/{video_url}"
            elif not video_url.startswith("http"):
                # If it's a relative path without media/, add it
                video_url = f"http://localhost:8000/media/videos/{os.path.basename(video_url)}"
            
            project["videoUrl"] = video_url
            project["status"] = "completed"
            project["renderProgress"] = 100
            await pm.save_project(project)

    async def get_render_status(self, task_id: str) -> Dict:
        """Get rendering status"""
        return render_tasks.get(task_id, {"status": "not_found"})
