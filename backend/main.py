from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

from api import story, characters, video, projects, ai_config, cinematic, flow, flow_pipeline, veo

app = FastAPI(title="AI Cinematic API", version="1.0.0")

# CORS middleware - Allow all localhost ports for development
app.add_middleware(
    CORSMiddleware,
    allow_origin_regex=r"http://localhost:\d+|http://127\.0\.0\.1:\d+",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files for media
os.makedirs("media", exist_ok=True)
os.makedirs("media/characters", exist_ok=True)
os.makedirs("media/videos", exist_ok=True)
os.makedirs("media/audio", exist_ok=True)
os.makedirs("media/images", exist_ok=True)

app.mount("/media", StaticFiles(directory="media"), name="media")

# Include routers
app.include_router(story.router, prefix="/api/story", tags=["story"])
app.include_router(characters.router, prefix="/api/characters", tags=["characters"])
app.include_router(video.router, prefix="/api/video", tags=["video"])
app.include_router(projects.router, prefix="/api/projects", tags=["projects"])
app.include_router(ai_config.router, prefix="/api/ai", tags=["ai"])
app.include_router(cinematic.router, prefix="/api/cinematic", tags=["cinematic"])
app.include_router(flow.router, prefix="/api/flow", tags=["flow"])
app.include_router(flow_pipeline.router, prefix="/api/flow", tags=["flow"])
app.include_router(veo.router, prefix="/api/veo", tags=["veo"])


@app.get("/")
async def root():
    return {"message": "AI Cinematic API", "version": "1.0.0"}


@app.get("/api/health")
async def health():
    """Health check endpoint"""
    try:
        from utils.ffmpeg import FFmpegProcessor
        ffmpeg = FFmpegProcessor()
        return {
            "status": "healthy",
            "ffmpeg": "available",
            "ffmpeg_path": ffmpeg.ffmpeg_path
        }
    except Exception as e:
        return {
            "status": "degraded",
            "ffmpeg": "unavailable",
            "error": str(e)
        }
