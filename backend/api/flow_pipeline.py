"""
Flow-Style Pipeline API
Main endpoint for prompt → video generation
"""

from fastapi import APIRouter, HTTPException, BackgroundTasks
from pydantic import BaseModel
from typing import Optional, Literal
import uuid
from datetime import datetime

from services.flow_video_pipeline import FlowVideoPipeline
from services.background_jobs import job_manager
from services.project_manager import ProjectManager

router = APIRouter()
pipeline = FlowVideoPipeline()


class FlowPromptRequest(BaseModel):
    prompt: str
    genre: Literal["cinematic", "sad", "emotional", "realistic", "documentary"] = "cinematic"
    mood: Literal["neutral", "melancholic", "hopeful", "tense", "peaceful"] = "neutral"
    style: Literal["cinematic", "documentary", "artistic", "realistic"] = "cinematic"
    targetDurationMinutes: int = 20


class FlowRefineRequest(BaseModel):
    text: Optional[str] = None
    mood: Optional[str] = None
    genre: Optional[str] = None
    style: Optional[str] = None
    duration: Optional[int] = None


@router.post("/create", response_model=dict)
async def create_from_prompt(
    request: FlowPromptRequest,
    background_tasks: BackgroundTasks
):
    """
    Main Flow-style endpoint: Prompt → Video
    """
    try:
        project_id = str(uuid.uuid4())
        
        # Create project record
        pm = ProjectManager()
        project_data = {
            "id": project_id,
            "storyId": None,
            "status": "generating",
            "renderProgress": 0,
            "statusMessage": "Interpreting prompt...",
            "createdAt": datetime.now().isoformat(),
            "updatedAt": datetime.now().isoformat(),
        }
        await pm.save_project(project_data)
        
        # Process prompt in background
        async def process_task():
            try:
                result = await pipeline.process_prompt(
                    prompt=request.prompt,
                    genre=request.genre,
                    mood=request.mood,
                    style=request.style,
                    target_duration_minutes=request.targetDurationMinutes,
                    project_id=project_id
                )
                
                # Update project with interpreted data
                project = await pm.get_project(project_id)
                if project:
                    project["storyId"] = result.get("storyId")
                    project["interpreted"] = result.get("interpreted")
                    await pm.save_project(project)
            except Exception as e:
                import traceback
                traceback.print_exc()
                project = await pm.get_project(project_id)
                if project:
                    project["status"] = "failed"
                    project["error"] = str(e)
                    await pm.save_project(project)
        
        background_tasks.add_task(process_task)
        
        return {
            "projectId": project_id,
            "status": "generating",
            "message": "Video creation started. Redirecting to preview..."
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to create video: {str(e)}")


@router.post("/refine/{project_id}", response_model=dict)
async def refine_video(
    project_id: str,
    request: FlowRefineRequest,
    background_tasks: BackgroundTasks
):
    """
    Refine existing video (Flow's refine step)
    """
    try:
        async def refine_task():
            await pipeline.refine_video(project_id, request.dict(exclude_none=True))
        
        background_tasks.add_task(refine_task)
        
        return {
            "projectId": project_id,
            "status": "refining",
            "message": "Video is being refined with your changes"
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to refine video: {str(e)}")


@router.get("/project/{project_id}")
async def get_flow_project(project_id: str):
    """Get Flow project with interpreted data"""
    pm = ProjectManager()
    project = await pm.get_project(project_id)
    
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    # Get story if available
    story_data = None
    if project.get("storyId"):
        from services.story_storage import StoryStorage
        story_storage = StoryStorage()
        story_data = await story_storage.get_story(project["storyId"])
    
    return {
        "projectId": project_id,
        "status": project.get("status"),
        "progress": project.get("renderProgress", 0),
        "videoUrl": project.get("videoUrl"),
        "interpreted": project.get("interpreted"),
        "story": story_data,
    }
