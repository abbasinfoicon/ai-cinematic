@echo off

REM Create necessary directories
if not exist "data" mkdir data
if not exist "media\characters" mkdir media\characters
if not exist "media\videos" mkdir media\videos
if not exist "media\audio" mkdir media\audio
if not exist "media\images" mkdir media\images

REM Start FastAPI server
uvicorn main:app --reload --port 8000
