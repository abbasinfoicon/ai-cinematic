# Cinematic Video Generation - Setup Guide

## Quick Start

### 1. Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Create .env file
cp .env.example .env  # Or create manually

# Edit .env and add your API keys
# See AI_PROVIDERS_SETUP.md for details

# Start backend
python run.py
```

### 2. Frontend Setup

```bash
# Install dependencies
npm install

# Start development server
npm run dev
```

### 3. Generate Your First Cinematic Video

1. Open http://localhost:3000/cinematic
2. Enter:
   - **Topic**: "A farmer's struggle during drought"
   - **Genre**: "sad"
   - **Duration**: 30 minutes
3. Click "Generate Cinematic Video"
4. Wait for generation (progress shown in real-time)
5. Preview and download when complete

## Features

### Cinematic Video Generation

- **Full Narrative**: Generates complete story (150-200 scenes)
- **Scene Details**: Each scene includes:
  - Camera angles (wide, medium, close-up, etc.)
  - Lighting (natural, golden-hour, dramatic, etc.)
  - Mood (melancholic, hopeful, tense, etc.)
  - Duration (8-12 seconds per scene)
- **Character Consistency**: Auto-generates character images if missing
- **Voice Generation**: Creates dialogue and narration voices
- **Video Rendering**: Combines all scenes into final video
- **Audio Mixing**: Mixes narration, dialogue, and background music
- **YouTube-Ready**: Final output in 1080p format

### Pages

- **`/cinematic`**: Generate long-form cinematic videos (10-40 minutes)
- **`/create`**: Generate quick stories (3-12 scenes)
- **`/scenes/[id]`**: Preview all scenes for a story
- **`/preview/[id]`**: Preview, download, and share videos
- **`/projects`**: View all your projects
- **`/characters`**: Manage characters

## API Endpoints

### Cinematic Generation

```bash
# Start generation
POST /api/cinematic/generate
{
  "topic": "Story topic",
  "genre": "sad",
  "targetDurationMinutes": 30,
  "additionalContext": "Optional context"
}

# Check status
GET /api/cinematic/project/{project_id}/status

# Get scenes
GET /api/cinematic/scenes/{story_id}
```

## Configuration

### AI Providers

See `AI_PROVIDERS_SETUP.md` for detailed setup.

**Recommended Setup**:
- **Gemini** (free) for stories and characters
- **OpenAI** (paid) for images and voices

### Environment Variables

```env
# AI Providers
AI_STORY_PROVIDER=gemini
AI_IMAGE_PROVIDER=openai
AI_VOICE_PROVIDER=openai
AI_CHARACTER_PROVIDER=gemini

# API Keys
GEMINI_API_KEY=your_key
OPENAI_API_KEY=your_key

# Flowise (optional)
FLOWISE_API_URL=http://localhost:3000
FLOWISE_API_KEY=your_key
```

## Architecture

See `CINEMATIC_ARCHITECTURE.md` for detailed architecture documentation.

## Troubleshooting

### Video Generation Stuck

1. Check backend logs for errors
2. Verify FFmpeg is installed: `ffmpeg -version`
3. Check API keys are valid
4. Ensure sufficient disk space

### Scene Generation Slow

- Normal for 150-200 scenes
- Progress updates every 2 seconds
- Can take 10-30 minutes depending on:
  - Number of scenes
  - AI provider speed
  - System resources

### Audio Issues

- Check TTS provider configuration
- Verify audio files are generated
- Check FFmpeg audio mixing logs

## Performance Tips

1. **Use Gemini for stories** (faster, free)
2. **Use OpenAI for images** (higher quality)
3. **Batch processing** handles 150-200 scenes efficiently
4. **Background jobs** prevent blocking

## Next Steps

1. Configure AI providers (see `AI_PROVIDERS_SETUP.md`)
2. Generate your first cinematic video
3. Customize characters and scenes
4. Export and share your videos

## Support

- Check `CINEMATIC_ARCHITECTURE.md` for architecture details
- Check `AI_PROVIDERS_SETUP.md` for AI provider setup
- Check backend logs for detailed error messages
