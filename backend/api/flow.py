"""
Flow-like API endpoints - Text-to-Video, Video Extension, etc.
Inspired by Google Flow (https://labs.google/flow/about)
"""

from fastapi import APIRouter, HTTPException, BackgroundTasks
from pydantic import BaseModel
from typing import List, Optional, Literal
import uuid
from datetime import datetime

from services.flow_video_generator import FlowVideoGenerator
from services.background_jobs import job_manager

router = APIRouter()
flow_generator = FlowVideoGenerator()


class TextToVideoRequest(BaseModel):
    prompt: str
    duration: int = 5
    style: Literal["cinematic", "realistic", "artistic", "documentary"] = "cinematic"
    aspect_ratio: str = "16:9"


class FramesToVideoRequest(BaseModel):
    frame_paths: List[str]
    duration_per_frame: float = 0.5
    transition: Literal["fade", "cut", "dissolve"] = "fade"


class ExtendVideoRequest(BaseModel):
    video_path: str
    extension_seconds: int
    style: Literal["seamless", "continuation"] = "seamless"
    prompt: Optional[str] = None


class InsertObjectRequest(BaseModel):
    video_path: str
    object_prompt: str
    position: Literal["center", "top-left", "top-right", "bottom-left", "bottom-right"] = "center"
    start_time: float = 0
    duration: float = 5


class SceneBuilderRequest(BaseModel):
    scenes: List[dict]  # List of scene dictionaries
    transitions: Optional[List[str]] = None


@router.post("/text-to-video")
async def text_to_video(request: TextToVideoRequest, background_tasks: BackgroundTasks):
    """
    Generate video directly from text prompt (like Flow's Text to Video).
    """
    try:
        job_id = f"text2video_{uuid.uuid4()}"
        
        async def generate_task():
            video_path = await flow_generator.text_to_video(
                prompt=request.prompt,
                duration=request.duration,
                style=request.style,
                aspect_ratio=request.aspect_ratio
            )
            job_manager.update_progress(job_id, 100, "Completed")
            return video_path
        
        background_tasks.add_task(generate_task)
        
        return {
            "jobId": job_id,
            "status": "processing",
            "message": "Text-to-video generation started"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to generate video: {str(e)}")


@router.post("/frames-to-video")
async def frames_to_video(request: FramesToVideoRequest, background_tasks: BackgroundTasks):
    """
    Generate video from multiple frames/images (like Flow's Frames to Video).
    """
    try:
        job_id = f"frames2video_{uuid.uuid4()}"
        
        async def generate_task():
            video_path = await flow_generator.frames_to_video(
                frame_paths=request.frame_paths,
                duration_per_frame=request.duration_per_frame,
                transition=request.transition
            )
            job_manager.update_progress(job_id, 100, "Completed")
            return video_path
        
        background_tasks.add_task(generate_task)
        
        return {
            "jobId": job_id,
            "status": "processing",
            "message": "Frames-to-video generation started"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to generate video: {str(e)}")


@router.post("/extend-video")
async def extend_video(request: ExtendVideoRequest, background_tasks: BackgroundTasks):
    """
    Extend existing video (like Flow's Video Extension).
    """
    try:
        job_id = f"extend_{uuid.uuid4()}"
        
        async def generate_task():
            video_path = await flow_generator.extend_video(
                video_path=request.video_path,
                extension_seconds=request.extension_seconds,
                style=request.style,
                prompt=request.prompt
            )
            job_manager.update_progress(job_id, 100, "Completed")
            return video_path
        
        background_tasks.add_task(generate_task)
        
        return {
            "jobId": job_id,
            "status": "processing",
            "message": "Video extension started"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to extend video: {str(e)}")


@router.post("/insert-object")
async def insert_object(request: InsertObjectRequest, background_tasks: BackgroundTasks):
    """
    Insert object into video (like Flow's Insert Object).
    """
    try:
        job_id = f"insert_{uuid.uuid4()}"
        
        async def generate_task():
            video_path = await flow_generator.insert_object(
                video_path=request.video_path,
                object_prompt=request.object_prompt,
                position=request.position,
                start_time=request.start_time,
                duration=request.duration
            )
            job_manager.update_progress(job_id, 100, "Completed")
            return video_path
        
        background_tasks.add_task(generate_task)
        
        return {
            "jobId": job_id,
            "status": "processing",
            "message": "Object insertion started"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to insert object: {str(e)}")


@router.post("/scenebuilder")
async def scenebuilder(request: SceneBuilderRequest, background_tasks: BackgroundTasks):
    """
    Build complex scenes with transitions (like Flow's Scenebuilder).
    """
    try:
        job_id = f"scenebuilder_{uuid.uuid4()}"
        
        async def generate_task():
            video_path = await flow_generator.scenebuilder(
                scenes=request.scenes,
                transitions=request.transitions
            )
            job_manager.update_progress(job_id, 100, "Completed")
            return video_path
        
        background_tasks.add_task(generate_task)
        
        return {
            "jobId": job_id,
            "status": "processing",
            "message": "Scenebuilder generation started"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to build scenes: {str(e)}")
