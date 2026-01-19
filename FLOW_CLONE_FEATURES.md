# Flow Clone Features

Inspired by [Google Flow](https://labs.google/flow/about) - AI filmmaking tool for creating cinematic clips, scenes and stories.

## Implemented Features

### ✅ 1. Text to Video
Generate videos directly from text prompts.

**API**: `POST /api/flow/text-to-video`
```json
{
  "prompt": "A farmer walking through a field at sunset",
  "duration": 5,
  "style": "cinematic",
  "aspect_ratio": "16:9"
}
```

**How it works**:
- Generates image from text prompt using AI
- Creates video with cinematic effects (zoom, pan, lighting)
- Outputs 1080p video

### ✅ 2. Frames to Video
Generate videos from multiple frames/images.

**API**: `POST /api/flow/frames-to-video`
```json
{
  "frame_paths": ["frame1.jpg", "frame2.jpg", "frame3.jpg"],
  "duration_per_frame": 0.5,
  "transition": "fade"
}
```

**How it works**:
- Takes multiple images/frames
- Creates video clips from each frame
- Concatenates with smooth transitions

### ✅ 3. Video Extension
Extend existing videos seamlessly.

**API**: `POST /api/flow/extend-video`
```json
{
  "video_path": "existing_video.mp4",
  "extension_seconds": 10,
  "style": "seamless",
  "prompt": "Continue the scene naturally"
}
```

**How it works**:
- Extracts last frame from video
- Generates extension clip
- Seamlessly concatenates

### ✅ 4. Insert Object
Add objects to existing videos.

**API**: `POST /api/flow/insert-object`
```json
{
  "video_path": "video.mp4",
  "object_prompt": "A bird flying",
  "position": "center",
  "start_time": 2.0,
  "duration": 5.0
}
```

**How it works**:
- Generates object image from prompt
- Overlays object on video at specified position
- Maintains video quality

### ✅ 5. Scenebuilder
Build complex scenes with transitions.

**API**: `POST /api/flow/scenebuilder`
```json
{
  "scenes": [
    {
      "prompt": "Sunrise over mountains",
      "duration": 5,
      "style": "cinematic"
    },
    {
      "prompt": "Person walking through forest",
      "duration": 8,
      "style": "realistic"
    }
  ],
  "transitions": ["fade", "dissolve"]
}
```

**How it works**:
- Generates video for each scene
- Applies transitions between scenes
- Creates cohesive narrative

## Current Architecture

### Video Generation Pipeline

```
Text Prompt
    ↓
AI Image Generation (OpenAI DALL-E / Gemini)
    ↓
FFmpeg Video Creation (Cinematic Effects)
    ↓
1080p Video Output
```

### Future Enhancements

To match Flow's capabilities more closely, integrate:

1. **Runway ML API** - True text-to-video generation
2. **Pika Labs API** - High-quality video generation
3. **Stability AI Video** - Open-source video models
4. **Google Veo API** - When available publicly

## Usage Examples

### Generate Video from Text

```bash
curl -X POST http://localhost:8000/api/flow/text-to-video \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "A cinematic shot of a detective walking through rain-soaked streets at night",
    "duration": 10,
    "style": "cinematic"
  }'
```

### Extend Video

```bash
curl -X POST http://localhost:8000/api/flow/extend-video \
  -H "Content-Type: application/json" \
  -d '{
    "video_path": "media/videos/existing.mp4",
    "extension_seconds": 15,
    "style": "seamless"
  }'
```

### Build Scene

```bash
curl -X POST http://localhost:8000/api/flow/scenebuilder \
  -H "Content-Type: application/json" \
  -d '{
    "scenes": [
      {"prompt": "Opening scene: Empty room", "duration": 3},
      {"prompt": "Character enters", "duration": 5},
      {"prompt": "Close-up of character's face", "duration": 4}
    ]
  }'
```

## Comparison with Google Flow

| Feature | Google Flow | Our Implementation |
|---------|-------------|-------------------|
| Text to Video | ✅ Veo 3.1 | ✅ AI Image + FFmpeg |
| Frames to Video | ✅ | ✅ |
| Video Extension | ✅ | ✅ |
| Insert Object | ✅ | ✅ |
| Scenebuilder | ✅ | ✅ |
| 1080p Upscaling | ✅ | ✅ |
| 4K Upscaling | ✅ (Ultra plan) | ⏳ Planned |
| Character Consistency | ✅ | ✅ |
| Asset Management | ✅ | ✅ |

## Next Steps

1. **Integrate True Text-to-Video APIs**:
   - Runway ML
   - Pika Labs
   - Stability AI

2. **Add 4K Upscaling**:
   - Use AI upscaling models
   - FFmpeg-based enhancement

3. **Improve Asset Management**:
   - Better character consistency
   - Asset library UI
   - Reference image management

4. **Enhanced Transitions**:
   - More transition types
   - AI-powered transitions
   - Custom transition effects

5. **Real-time Preview**:
   - Live preview during generation
   - Iterative editing
   - Quick adjustments

## Configuration

No additional configuration needed! Uses existing AI providers:

- **Image Generation**: OpenAI DALL-E (if configured)
- **Video Processing**: FFmpeg
- **Audio**: Existing voice engine

Set in `backend/.env`:
```env
AI_IMAGE_PROVIDER=openai
OPENAI_API_KEY=your_key
```

## Documentation

- See `CINEMATIC_ARCHITECTURE.md` for overall architecture
- See `AI_PROVIDERS_SETUP.md` for AI provider setup
- See `CINEMATIC_SETUP.md` for usage guide
