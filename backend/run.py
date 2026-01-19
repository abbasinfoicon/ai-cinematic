"""
FastAPI startup script with directory initialization
"""
import os
import uvicorn

# Create necessary directories
directories = [
    "data",
    "media",
    "media/characters",
    "media/videos",
    "media/audio",
    "media/images",
]

for directory in directories:
    os.makedirs(directory, exist_ok=True)

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
