#!/bin/bash

# Create necessary directories
mkdir -p data
mkdir -p media/characters
mkdir -p media/videos
mkdir -p media/audio
mkdir -p media/images

# Start FastAPI server
uvicorn main:app --reload --port 8000
