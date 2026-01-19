from fastapi import APIRouter, HTTPException, BackgroundTasks
from pydantic import BaseModel
from typing import Optional, List
import uuid
from datetime import datetime

from services.project_manager import ProjectManager
from services.story_storage import StoryStorage

router = APIRouter()
project_manager = ProjectManager()
story_storage = StoryStorage()


class ProjectCreate(BaseModel):
    storyId: str


class ProjectResponse(BaseModel):
    id: str
    storyId: str
    story: dict
    status: str
    videoUrl: Optional[str] = None
    renderProgress: Optional[int] = None
    createdAt: str
    updatedAt: str


@router.get("/", response_model=List[ProjectResponse])
async def get_projects():
    """Get all projects"""
    projects = await project_manager.get_all_projects()
    return [ProjectResponse(**p) for p in projects]


@router.get("/{project_id}", response_model=ProjectResponse)
async def get_project(project_id: str):
    """Get a specific project"""
    project = await project_manager.get_project(project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    return ProjectResponse(**project)


@router.post("/", response_model=ProjectResponse)
async def create_project(project: ProjectCreate):
    """Create a new project"""
    project_id = str(uuid.uuid4())
    now = datetime.now().isoformat()

    # Get story data
    story = await story_storage.get_story(project.storyId)
    if not story:
        raise HTTPException(status_code=404, detail="Story not found")

    project_data = {
        "id": project_id,
        "storyId": project.storyId,
        "story": story,
        "status": "draft",
        "videoUrl": None,
        "renderProgress": None,
        "createdAt": now,
        "updatedAt": now,
    }

    await project_manager.save_project(project_data)

    return ProjectResponse(**project_data)


@router.post("/{project_id}/render", response_model=ProjectResponse)
async def start_render(project_id: str, background_tasks: BackgroundTasks):
    """Start rendering a project"""
    project = await project_manager.get_project(project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    project["status"] = "rendering"
    project["renderProgress"] = 0
    project["updatedAt"] = datetime.now().isoformat()

    await project_manager.save_project(project)

    # Start background render task using FastAPI BackgroundTasks
    from services.video_engine import VideoEngine

    video_engine = VideoEngine()
    task_id = await video_engine.start_render(project_id, project["storyId"])
    
    # Add the render task to background tasks
    background_tasks.add_task(
        video_engine._render_video,
        task_id,
        project_id,
        project["storyId"]
    )

    return ProjectResponse(**project)


@router.get("/{project_id}/progress")
async def get_project_progress(project_id: str):
    """Get rendering progress for a project"""
    project = await project_manager.get_project(project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    # Check render_tasks for latest progress
    from services.video_engine import render_tasks
    
    task_id = f"render_{project_id}"
    if task_id in render_tasks:
        task_info = render_tasks[task_id]
        # Sync progress from render_tasks to project
        if task_info.get("progress", 0) != project.get("renderProgress", 0):
            project["renderProgress"] = task_info.get("progress", 0)
            project["status"] = task_info.get("status", project.get("status", "draft"))
            # Also sync error if present
            if "error" in task_info:
                project["error"] = task_info["error"]
            await project_manager.save_project(project)

    return {
        "progress": project.get("renderProgress", 0),
        "status": project.get("status", "draft"),
        "error": project.get("error"),
    }
