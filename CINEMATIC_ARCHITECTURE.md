# Cinematic Video Generation System - Architecture

## Overview

Complete AI-powered cinematic video generation system that creates 10-40 minute realistic emotional videos from a single story idea. The system generates 150-200 scenes (8-12 seconds each) with detailed cinematic prompts, character consistency, realistic voices, and YouTube-ready final videos.

## Architecture

### Tech Stack

- **Frontend**: Next.js 15 (App Router), TypeScript, Tailwind CSS, Shadcn UI, Zustand
- **Backend**: Python 3.13, FastAPI, Async APIs, Background Jobs
- **AI Orchestration**: Flowise (optional), Gemini, OpenAI
- **Video Processing**: FFmpeg
- **Storage**: Local filesystem

### System Flow

```
User Input (Topic + Genre + Duration)
    ↓
Cinematic Story Engine
    ├─ Generate Full Narrative (150-200 scenes)
    ├─ Create Character Registry
    └─ Generate Scene Details (camera, lighting, mood)
    ↓
Scene Generator (Batch Processing)
    ├─ Process scenes in batches (20 at a time)
    └─ Generate cinematic prompts
    ↓
Video Engine
    ├─ Generate Character Images (auto if missing)
    ├─ Generate Voices (dialogue + narration)
    ├─ Create Scene Videos (FFmpeg)
    ├─ Combine Scenes
    └─ Mix Audio (voice + music)
    ↓
Final Video (1080p, YouTube-ready)
```

## Core Components

### 1. Cinematic Story Engine (`backend/services/cinematic_story_engine.py`)

**Purpose**: Generates full narratives and splits into 150-200 scenes with detailed cinematic descriptions.

**Key Features**:
- Generates scenes based on target duration (10-40 minutes)
- Each scene includes:
  - Scene title and description
  - Cinematic visual prompt
  - Camera angle (wide, medium, close-up, etc.)
  - Lighting (natural, golden-hour, dramatic, etc.)
  - Mood (melancholic, hopeful, tense, etc.)
  - Duration (8-12 seconds)
  - Optional narration and dialogue

**Integration**: Uses AI providers (Gemini/OpenAI/Flowise) for story generation, falls back to structured generation.

### 2. Scene Generator (`backend/services/scene_generator.py`)

**Purpose**: Batch processes scenes for efficient generation.

**Key Features**:
- Processes scenes in batches (20 at a time)
- Handles 150-200 scenes efficiently
- Progress tracking for long operations

### 3. Cinematic Video Engine (`backend/services/cinematic_video_engine.py`)

**Purpose**: Orchestrates the full video rendering pipeline.

**Pipeline Steps**:
1. Generate full narrative (150-200 scenes)
2. Prepare characters (auto-generate images if missing)
3. Generate voices (dialogue + narration)
4. Create scene videos in batches
5. Combine all scenes
6. Mix audio (narration + dialogue + background music)
7. Sync audio with video
8. Finalize (1080p, YouTube-ready)

**Key Features**:
- Batch processing for efficiency
- Progress tracking and status updates
- Error handling and recovery
- Auto-generation of missing content

### 4. Audio Mixer (`backend/services/audio_mixer.py`)

**Purpose**: Mixes voice-over narration with background music.

**Key Features**:
- Volume balancing (voice vs. music)
- Fade in/out effects
- Combines multiple narration segments
- Synchronization with video

### 5. Background Job System (`backend/services/background_jobs.py`)

**Purpose**: Manages long-running tasks safely.

**Key Features**:
- Job tracking and status updates
- Error handling
- Progress reporting
- Integration with FastAPI BackgroundTasks

### 6. FFmpeg Processor (`backend/utils/ffmpeg.py`)

**Purpose**: Handles all video processing operations.

**Operations**:
- Image to video conversion
- Cinematic effects (zoom, pan, lighting, color grading)
- Video concatenation
- Audio mixing
- Final video encoding (1080p, YouTube-ready)

## API Endpoints

### Cinematic Video Generation

- `POST /api/cinematic/generate` - Start cinematic video generation
- `GET /api/cinematic/project/{project_id}/status` - Get generation status
- `GET /api/cinematic/scenes/{story_id}` - Get all scenes for a story
- `POST /api/cinematic/regenerate-scene/{project_id}/{scene_number}` - Regenerate a scene
- `POST /api/cinematic/regenerate-audio/{project_id}` - Regenerate audio

### Standard Endpoints

- `POST /api/story/generate` - Generate short story (5-10 scenes)
- `GET /api/projects` - List all projects
- `GET /api/projects/{id}` - Get project details
- `POST /api/projects/{id}/render` - Start video rendering

## Frontend Components

### 1. Cinematic Generation Page (`app/cinematic/page.tsx`)

**Features**:
- Input form (topic, genre, duration)
- Real-time progress tracking
- Status updates during generation
- Automatic redirect to preview when complete

### 2. Scene Preview (`app/scenes/[id]/page.tsx`)

**Features**:
- Grid view of all scenes
- Scene details (camera angle, lighting, mood)
- Dialogue and narration display
- Scene metadata

### 3. Video Preview (`app/preview/[id]/page.tsx`)

**Features**:
- Video player
- Progress tracking
- Download and share buttons
- Scene timeline
- Edit options

## Data Models

### Cinematic Scene

```typescript
{
  sceneNumber: number;
  title: string;
  description: string;
  cinematicPrompt: string;
  cameraAngle: "wide" | "medium" | "close-up" | ...;
  lighting: "natural" | "golden-hour" | "dramatic" | ...;
  mood: string;
  duration: number; // 8-12 seconds
  narration?: string;
  dialogue: Array<{
    characterId: string;
    characterName: string;
    text: string;
    emotion?: string;
  }>;
}
```

### Project

```typescript
{
  id: string;
  storyId: string;
  status: "generating" | "rendering" | "completed" | "failed";
  renderProgress: number; // 0-100
  statusMessage: string;
  videoUrl?: string;
  error?: string;
}
```

## AI Provider Integration

### Supported Providers

1. **Gemini** (Free tier available)
   - Story generation
   - Character generation
   - Scene generation

2. **OpenAI** (Paid)
   - Story generation
   - Image generation (DALL-E)
   - Voice generation (TTS)

3. **Flowise** (Self-hosted, optional)
   - Custom workflows
   - All generation types

### Configuration

Set in `backend/.env`:

```env
AI_STORY_PROVIDER=gemini
AI_IMAGE_PROVIDER=openai
AI_VOICE_PROVIDER=openai
AI_CHARACTER_PROVIDER=gemini

GEMINI_API_KEY=your_key
OPENAI_API_KEY=your_key

# Flowise (optional)
FLOWISE_API_URL=http://localhost:3000
FLOWISE_API_KEY=your_key
```

## Video Processing Pipeline

### Scene Video Creation

1. Load character reference image
2. Apply cinematic effects based on scene metadata:
   - Camera movement (zoom, pan, static)
   - Lighting adjustments
   - Color grading
   - Duration (8-12 seconds)
3. Export as MP4

### Audio Processing

1. Generate dialogue voices (character-specific)
2. Generate narration (narrator voice)
3. Combine narration segments
4. Mix with background music (optional)
5. Apply fade in/out
6. Sync with video timeline

### Final Video Assembly

1. Concatenate all scene videos
2. Add mixed audio track
3. Encode to 1080p (H.264, AAC)
4. YouTube-ready format

## Performance Considerations

### Batch Processing

- Scenes processed in batches of 20
- Prevents memory issues with 150-200 scenes
- Allows progress tracking

### Background Jobs

- Long-running tasks run asynchronously
- Progress updates via database
- Error handling and recovery

### Caching

- Character images cached after generation
- Scene videos cached during processing
- Final video stored for download

## Error Handling

### Graceful Degradation

- Falls back to placeholder if AI fails
- Continues processing if individual scenes fail
- Reports errors but doesn't crash

### Recovery

- Can regenerate individual scenes
- Can regenerate audio separately
- Can restart from any step

## Scalability

### Current Limitations

- Single server processing
- Local filesystem storage
- Synchronous scene generation

### Future Enhancements

- Distributed processing (Celery, Redis)
- Cloud storage (S3, etc.)
- Parallel scene generation
- Queue system for multiple projects

## Security

### API Authentication

- Flowise API key authentication
- CORS configuration for frontend
- Input validation on all endpoints

### File Security

- Media files served via FastAPI static files
- Character images protected
- Video files accessible via project ID

## Monitoring & Logging

### Progress Tracking

- Real-time progress updates
- Status messages for each step
- Error logging

### Health Checks

- `/api/health` endpoint
- FFmpeg availability check
- AI provider status

## Usage Examples

### Generate Cinematic Video

```bash
curl -X POST http://localhost:8000/api/cinematic/generate \
  -H "Content-Type: application/json" \
  -d '{
    "topic": "A farmer's struggle during drought",
    "genre": "sad",
    "targetDurationMinutes": 30
  }'
```

### Check Status

```bash
curl http://localhost:8000/api/cinematic/project/{project_id}/status
```

### Get Scenes

```bash
curl http://localhost:8000/api/cinematic/scenes/{story_id}
```

## Folder Structure

```
backend/
├── api/
│   ├── cinematic.py          # Cinematic video endpoints
│   ├── story.py              # Story generation endpoints
│   ├── projects.py            # Project management
│   └── ...
├── services/
│   ├── cinematic_story_engine.py    # Full narrative generation
│   ├── cinematic_video_engine.py    # Video rendering pipeline
│   ├── scene_generator.py            # Batch scene processing
│   ├── audio_mixer.py                # Audio mixing
│   ├── background_jobs.py           # Job management
│   └── ai_providers/                # AI provider integrations
├── utils/
│   └── ffmpeg.py                    # FFmpeg wrapper
└── media/                            # Generated media files

frontend/
├── app/
│   ├── cinematic/                   # Cinematic generation page
│   ├── scenes/[id]/                 # Scene preview
│   ├── preview/[id]/                # Video preview
│   └── ...
└── components/
    └── ui/                           # Shadcn UI components
```

## Best Practices

1. **Modular Design**: Each service handles one responsibility
2. **Error Handling**: Graceful degradation at every step
3. **Progress Tracking**: Real-time updates for long operations
4. **Resource Management**: Batch processing to prevent overload
5. **Type Safety**: TypeScript types match Python models
6. **Documentation**: Clear code comments and architecture docs

## Next Steps

1. Add background music library
2. Implement scene editing UI
3. Add video export options (different resolutions)
4. Implement sharing functionality
5. Add analytics and usage tracking
