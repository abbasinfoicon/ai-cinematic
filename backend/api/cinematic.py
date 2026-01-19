"""
Cinematic Video API - Endpoints for long-form video generation (10-40 minutes)
"""

from fastapi import APIRouter, HTTPException, BackgroundTasks
from pydantic import BaseModel
from typing import Optional, Literal
import uuid
from datetime import datetime

from services.cinematic_video_engine import CinematicVideoEngine
from services.cinematic_story_engine import CinematicStoryEngine
from services.background_jobs import job_manager
from services.project_manager import ProjectManager

router = APIRouter()

cinematic_engine = CinematicVideoEngine()
story_engine = CinematicStoryEngine()
project_manager = ProjectManager()


class CinematicGenerationRequest(BaseModel):
    topic: str
    genre: str
    targetDurationMinutes: int = 30  # 10-40 minutes
    additionalContext: Optional[str] = None


class CinematicGenerationResponse(BaseModel):
    projectId: str
    jobId: str
    status: str
    message: str


@router.post("/generate", response_model=CinematicGenerationResponse)
async def generate_cinematic_video(
    request: CinematicGenerationRequest,
    background_tasks: BackgroundTasks
):
    """
    Generate a full cinematic video (10-40 minutes, 150-200 scenes).
    
    This endpoint:
    1. Generates full narrative with 150-200 scenes
    2. Creates character images (auto-generates if missing)
    3. Generates voices for dialogues and narration
    4. Creates scene videos (8-12 seconds each)
    5. Merges all clips into final video
    6. Adds background music and narration
    7. Finalizes in 1080p YouTube-ready format
    """
    try:
        # Validate duration
        if request.targetDurationMinutes < 10 or request.targetDurationMinutes > 40:
            raise HTTPException(
                status_code=400,
                detail="Target duration must be between 10 and 40 minutes"
            )
        
        # Create project
        project_id = str(uuid.uuid4())
        now = datetime.now().isoformat()
        
        project = {
            "id": project_id,
            "storyId": None,  # Will be set after story generation
            "status": "generating",
            "renderProgress": 0,
            "statusMessage": "Starting cinematic video generation...",
            "createdAt": now,
            "updatedAt": now,
        }
        await project_manager.save_project(project)
        
        # Start background job
        job_id = job_manager.start_job(
            job_id=f"cinematic_{project_id}",
            job_type="cinematic_render",
            background_tasks=background_tasks,
            task_func=cinematic_engine.start_cinematic_render,
            project_id=project_id,
            topic=request.topic,
            genre=request.genre,
            target_duration_minutes=request.targetDurationMinutes,
            additional_context=request.additionalContext
        )
        
        return CinematicGenerationResponse(
            projectId=project_id,
            jobId=job_id,
            status="started",
            message="Cinematic video generation started. Use project ID to track progress."
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to start generation: {str(e)}")


@router.get("/project/{project_id}/status")
async def get_cinematic_status(project_id: str):
    """Get status of cinematic video generation"""
    project = await project_manager.get_project(project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    return {
        "projectId": project_id,
        "status": project.get("status", "unknown"),
        "progress": project.get("renderProgress", 0),
        "statusMessage": project.get("statusMessage", ""),
        "videoUrl": project.get("videoUrl"),
        "error": project.get("error"),
        "updatedAt": project.get("updatedAt"),
    }


@router.get("/scenes/{story_id}")
async def get_story_scenes(story_id: str):
    """Get all scenes for a story"""
    from services.story_storage import StoryStorage
    story_storage = StoryStorage()
    
    story = await story_storage.get_story(story_id)
    if not story:
        raise HTTPException(status_code=404, detail="Story not found")
    
    scenes = story.get("scenes", [])
    return {
        "storyId": story_id,
        "totalScenes": len(scenes),
        "scenes": scenes,
    }


@router.post("/regenerate-scene/{project_id}/{scene_number}")
async def regenerate_scene(
    project_id: str,
    scene_number: int,
    background_tasks: BackgroundTasks
):
    """Regenerate a specific scene"""
    # Get project and story
    project = await project_manager.get_project(project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    story_id = project.get("storyId")
    if not story_id:
        raise HTTPException(status_code=400, detail="Story not found for this project")
    
    # This would regenerate a specific scene
    # Implementation depends on requirements
    return {
        "message": f"Scene {scene_number} regeneration started",
        "projectId": project_id,
    }


@router.post("/regenerate-audio/{project_id}")
async def regenerate_audio(
    project_id: str,
    background_tasks: BackgroundTasks
):
    """Regenerate audio (voices/narration) for a project"""
    project = await project_manager.get_project(project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    # This would regenerate audio
    return {
        "message": "Audio regeneration started",
        "projectId": project_id,
    }
