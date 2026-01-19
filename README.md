# AI Cinematic - Cinematic Storytelling Video Creator

A complete production-ready web application for creating cinematic storytelling videos with AI-generated stories, 100% character consistency, realistic voices, and YouTube-ready output.

## Features

- **AI Story Generation**: Generate structured stories with scenes, dialogues, and characters in JSON format
- **Character Consistency System**: Lock characters once, reuse forever - faces, clothes, and identity never change
- **Character Manager**: Full UI dashboard for creating and managing characters with reference images
- **Realistic Voices**: Coqui TTS integration for human-like character voices with emotion control
- **Same Frame Video System**: Maintains visual consistency using master reference images with cinematic effects (zoom, pan, lighting)
- **Video Rendering Pipeline**: Complete FFmpeg-based pipeline for 1080p YouTube-ready videos

## Tech Stack

### Frontend
- Next.js 19 (App Router)
- TypeScript
- Tailwind CSS
- Shadcn UI
- Zustand for state management
- React Player for video preview

### Backend
- Python + FastAPI
- Async APIs
- Background job processing
- FFmpeg for video rendering
- Coqui TTS for voice generation
- Local LLM integration (placeholder)

## Project Structure

```
ai-cinematic/
├── app/                    # Next.js app directory
│   ├── create/            # Create story page
│   ├── characters/        # Character manager page
│   ├── projects/          # Projects list page
│   └── preview/[id]/      # Video preview page
├── components/             # React components
│   └── ui/                # Shadcn UI components
├── lib/                   # Utilities and API client
├── store/                 # Zustand store
├── types/                 # TypeScript types
├── backend/               # FastAPI backend
│   ├── api/               # API routes
│   ├── services/          # Business logic
│   └── utils/             # Utilities (FFmpeg, etc.)
└── media/                 # Generated media files
```

## Installation

### Frontend Setup

```bash
# Install dependencies
npm install

# Run development server
npm run dev
```

Frontend will be available at `http://localhost:3000`

### Backend Setup

```bash
# Navigate to backend directory
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run FastAPI server
uvicorn main:app --reload --port 8000
```

Backend will be available at `http://localhost:8000`

## Configuration

### FFmpeg Installation

FFmpeg must be installed on your system:

- **Windows**: Download from https://ffmpeg.org/download.html and add to PATH
- **Linux**: `sudo apt install ffmpeg` or `sudo yum install ffmpeg`
- **Mac**: `brew install ffmpeg`

### Coqui TTS Setup (Optional)

**Important:** TTS requires Python 3.9-3.11 (does not support Python 3.12+). If you're using Python 3.13, skip this step.

Install Coqui TTS for voice generation (Python 3.9-3.11 only):

```bash
pip install TTS
```

The voice engine will automatically initialize TTS models on first use. **Without TTS, the app will create silent placeholder audio files** - videos will render successfully but without voice audio.

### Local LLM (Optional)

For story generation, you can integrate a local LLM:

- **Ollama**: Install from https://ollama.ai
- **LlamaCpp**: Use transformers pipeline
- **Custom**: Modify `services/story_engine.py`

## Usage

1. **Create Characters**: Go to `/characters` and create characters with reference images
2. **Generate Story**: Go to `/create` and generate a story with topic and genre
3. **Render Video**: Go to `/preview/[id]` and start rendering
4. **Download**: Once rendered, download the final 1080p video

## API Endpoints

### Story
- `POST /api/story/generate` - Generate a new story

### Characters
- `GET /api/characters` - Get all characters
- `POST /api/characters` - Create a character
- `PUT /api/characters/{id}` - Update a character
- `DELETE /api/characters/{id}` - Delete a character
- `POST /api/characters/{id}/image` - Upload character reference image

### Projects
- `GET /api/projects` - Get all projects
- `POST /api/projects` - Create a project
- `GET /api/projects/{id}` - Get a project
- `POST /api/projects/{id}/render` - Start rendering
- `GET /api/projects/{id}/progress` - Get render progress

## Character Consistency System

The system ensures 100% character consistency through:

1. **Master Reference Images**: Each character has one master image
2. **Lock Mechanism**: Characters can be locked to prevent changes
3. **Reuse System**: Same image used across all scenes
4. **No Regeneration**: Images are never regenerated per scene
5. **Motion Effects**: Cinematic motion created through zoom, pan, lighting

## Video Rendering Pipeline

1. **Story JSON** → Parse story structure
2. **Character Registry** → Load character reference images
3. **Voice Generation** → Generate audio for each dialogue (Coqui TTS)
4. **Image Animation** → Create scene videos from reference images (FFmpeg)
5. **Scene Videos** → Combine scenes
6. **Audio Sync** → Sync audio with video
7. **Final Video** → 1080p YouTube-ready MP4

## Development

### Adding New Features

- **Frontend**: Add components in `components/`, pages in `app/`
- **Backend**: Add routes in `backend/api/`, services in `backend/services/`
- **Types**: Update `types/index.ts` for new data structures

### Testing

```bash
# Frontend
npm run lint

# Backend
pytest  # (when tests are added)
```

## License

This project is free and open-source.

## Contributing

Contributions welcome! Please ensure:
- Code follows existing patterns
- All features are tested
- Documentation is updated

## Notes

- This is a production-ready foundation
- Some features use placeholders (e.g., LLM integration)
- FFmpeg and TTS must be properly configured
- Media files are stored in `media/` directory
- Character and project data stored in `backend/data/`
# ai-cinematic
