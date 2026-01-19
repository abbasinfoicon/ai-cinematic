from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional

from services.video_engine import VideoEngine

router = APIRouter()
video_engine = VideoEngine()


class RenderRequest(BaseModel):
    projectId: str
    storyId: str


@router.post("/render")
async def render_video(request: RenderRequest):
    """Start video rendering process"""
    try:
        task_id = await video_engine.start_render(request.projectId, request.storyId)
        return {"taskId": task_id, "status": "started"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to start render: {str(e)}")


@router.get("/status/{task_id}")
async def get_render_status(task_id: str):
    """Get rendering status"""
    status = await video_engine.get_render_status(task_id)
    return status
