"""
Google Veo API Endpoints
Provides REST API for Veo video generation
"""

from fastapi import APIRouter, HTTPException, UploadFile, File, BackgroundTasks
from pydantic import BaseModel
from typing import Optional, List
import os

from services.veo_generator import VeoGenerator

router = APIRouter()
veo_generator = VeoGenerator()


class VeoTextToVideoRequest(BaseModel):
    prompt: str
    duration: int = 10
    resolution: str = "1080p"
    aspect_ratio: str = "16:9"
    model: Optional[str] = None
    negative_prompt: Optional[str] = None
    seed: Optional[int] = None
    style: str = "cinematic"


class VeoImageToVideoRequest(BaseModel):
    prompt: Optional[str] = None
    duration: int = 10
    resolution: str = "1080p"
    aspect_ratio: str = "16:9"
    model: Optional[str] = None


class VeoExtendVideoRequest(BaseModel):
    prompt: Optional[str] = None
    duration: int = 5
    model: Optional[str] = None


@router.post("/text-to-video")
async def text_to_video(request: VeoTextToVideoRequest):
    """
    Generate video from text using Google Veo.
    """
    try:
        result = await veo_generator.text_to_video(
            prompt=request.prompt,
            duration=request.duration,
            resolution=request.resolution,
            aspect_ratio=request.aspect_ratio,
            model=request.model,
            negative_prompt=request.negative_prompt,
            seed=request.seed,
            style=request.style
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/image-to-video")
async def image_to_video(
    file: UploadFile = File(...),
    prompt: Optional[str] = None,
    duration: int = 10,
    resolution: str = "1080p",
    aspect_ratio: str = "16:9",
    model: Optional[str] = None
):
    """
    Generate video from image using Google Veo.
    """
    try:
        # Save uploaded file temporarily
        temp_dir = os.path.join(os.getcwd(), "media", "temp")
        os.makedirs(temp_dir, exist_ok=True)
        
        temp_path = os.path.join(temp_dir, file.filename)
        with open(temp_path, "wb") as f:
            content = await file.read()
            f.write(content)
        
        result = await veo_generator.image_to_video(
            image_path=temp_path,
            prompt=prompt,
            duration=duration,
            resolution=resolution,
            aspect_ratio=aspect_ratio,
            model=model
        )
        
        # Clean up temp file
        if os.path.exists(temp_path):
            os.remove(temp_path)
        
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/extend-video")
async def extend_video(
    file: UploadFile = File(...),
    prompt: Optional[str] = None,
    duration: int = 5,
    model: Optional[str] = None
):
    """
    Extend an existing video using Google Veo.
    """
    try:
        # Save uploaded file temporarily
        temp_dir = os.path.join(os.getcwd(), "media", "temp")
        os.makedirs(temp_dir, exist_ok=True)
        
        temp_path = os.path.join(temp_dir, file.filename)
        with open(temp_path, "wb") as f:
            content = await file.read()
            f.write(content)
        
        result = await veo_generator.extend_video(
            video_path=temp_path,
            prompt=prompt,
            duration=duration,
            model=model
        )
        
        # Clean up temp file
        if os.path.exists(temp_path):
            os.remove(temp_path)
        
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/models")
async def list_models():
    """
    List available Veo models.
    """
    return {
        "models": list(veo_generator.models.values()),
        "default": veo_generator.default_model
    }
