# Google Veo Integration Setup Guide

Complete guide for integrating Google Veo with Hugging Face and Gradio.

## Overview

This integration adds:
- **Google Veo** - Advanced video generation via Gemini API
- **Gradio UI** - Clean, Flow-like interface
- **Hugging Face Spaces** - Easy deployment and sharing

## Prerequisites

1. **Google Cloud Account** (for Veo API access)
2. **Gemini API Key** (get from [Google AI Studio](https://makersuite.google.com/app/apikey))
3. **Python 3.11+**

## Step 1: Get Google Veo API Access

### Option A: Via Gemini API (Recommended)

1. Go to [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Create a new API key
3. Copy the API key

### Option B: Via Vertex AI

1. Create a Google Cloud Project
2. Enable Vertex AI API
3. Create a service account
4. Download credentials JSON

## Step 2: Install Dependencies

```bash
cd backend
pip install -r requirements.txt
```

New dependencies:
- `gradio>=4.0.0` - UI framework
- `google-generativeai>=0.3.0` - Gemini API client
- `google-cloud-aiplatform>=1.38.0` - Vertex AI (optional)

## Step 3: Configure Environment

Create `.env` file in `backend/`:

```bash
# Required
GEMINI_API_KEY=your_gemini_api_key_here

# Optional
GCP_PROJECT_ID=your_project_id
GCP_LOCATION=us-central1
VEO_MODEL=veo-3.0-generate-001
```

## Step 4: Test Veo Integration

```bash
cd backend
python -c "
import asyncio
from services.veo_generator import VeoGenerator

async def test():
    veo = VeoGenerator()
    result = await veo.text_to_video(
        prompt='A beautiful sunset over mountains',
        duration=5
    )
    print(f'Video generated: {result[\"videoUrl\"]}')

asyncio.run(test())
"
```

## Step 5: Run Gradio UI

### Local Development

```bash
# Option 1: From project root
python app.py

# Option 2: From backend directory
cd backend
python run_gradio.py

# Option 3: Direct (from backend)
cd backend
python gradio_app.py
```

Access at: http://localhost:7860

### Production (with FastAPI)

```bash
# Start FastAPI backend
cd backend
python run.py

# In another terminal, start Gradio
python app.py
```

## Step 6: Deploy to Hugging Face Spaces

### Quick Deploy

1. **Create Space:**
   - Go to https://huggingface.co/spaces
   - Click "Create new Space"
   - Choose "Gradio" SDK
   - Name: `your-username/ai-cinematic-veo`

2. **Upload Files:**
   ```
   your-space/
   ├── app.py
   ├── requirements.txt
   ├── README.md
   └── backend/
       ├── services/
       │   ├── veo_generator.py
       │   └── ...
       └── ...
   ```

3. **Set Secrets:**
   - Space Settings → Secrets
   - Add `GEMINI_API_KEY`

4. **Create `requirements.txt` (root):**
   ```txt
   gradio>=4.0.0
   fastapi>=0.115.0
   aiohttp>=3.9.0
   google-generativeai>=0.3.0
   Pillow>=10.4.0
   numpy>=2.0.0
   edge-tts>=6.1.0
   ```

5. **Create `README.md` (for Space):**
   ```markdown
   ---
   title: AI Cinematic Video Generator
   emoji: 🎬
   colorFrom: gray
   colorTo: black
   sdk: gradio
   sdk_version: 4.0.0
   app_file: app.py
   pinned: false
   ---
   ```

## API Usage

### REST API Endpoints

```bash
# Text-to-Video
curl -X POST http://localhost:8000/api/veo/text-to-video \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "A farmer in a field",
    "duration": 10,
    "resolution": "1080p",
    "style": "cinematic"
  }'

# Image-to-Video
curl -X POST http://localhost:8000/api/veo/image-to-video \
  -F "file=@image.jpg" \
  -F "prompt=Animate this image" \
  -F "duration=10"
```

### Python SDK

```python
from services.veo_generator import VeoGenerator

veo = VeoGenerator()

# Text-to-Video
result = await veo.text_to_video(
    prompt="A cinematic scene",
    duration=10,
    resolution="1080p",
    style="cinematic"
)

# Image-to-Video
result = await veo.image_to_video(
    image_path="path/to/image.jpg",
    prompt="Animate with camera movement",
    duration=10
)

# Extend Video
result = await veo.extend_video(
    video_path="path/to/video.mp4",
    prompt="Continue the scene",
    duration=5
)
```

## Features

### 1. Text-to-Video
- Generate videos from text prompts
- Control duration, resolution, aspect ratio
- Style options (cinematic, realistic, artistic)
- Reference images for style guidance

### 2. Image-to-Video
- Animate static images
- Optional text prompts for guidance
- Smooth camera movements
- High-quality output

### 3. Video Extension
- Extend existing videos
- Maintain visual consistency
- Natural transitions

### 4. Flow-Style Storytelling
- Full cinematic story generation
- Character consistency
- Multiple scenes
- Realistic voices

## Troubleshooting

### Error: "GEMINI_API_KEY not set"
- Set `GEMINI_API_KEY` in `.env` file
- Or export as environment variable

### Error: "Veo API error"
- Check API key is valid
- Verify Veo model is available
- System will fallback to FFmpeg generation

### Error: "Model not found"
- Check `VEO_MODEL` environment variable
- Use one of: `veo-3.0-generate-001`, `veo-3.0-fast-generate-001`

### Gradio UI not loading
- Check port 7860 is available
- Try different port: `PORT=7861 python app.py`

## Cost Considerations

- **Veo API**: Pay-per-use (check Google Cloud pricing)
- **Fast models**: Lower cost, faster generation
- **High-quality models**: Higher cost, better quality
- **Fallback**: Free (uses FFmpeg + AI images)

## Best Practices

1. **Use Fast Models** for testing/development
2. **Use High-Quality Models** for production
3. **Cache Results** to avoid regenerating
4. **Monitor API Usage** to control costs
5. **Set Duration Limits** (5-60 seconds)

## Next Steps

1. ✅ Set up Veo API access
2. ✅ Install dependencies
3. ✅ Configure environment
4. ✅ Test integration
5. ✅ Deploy to Hugging Face Spaces
6. ✅ Customize UI
7. ✅ Add authentication (production)

## Resources

- [Google Veo Documentation](https://cloud.google.com/vertex-ai/generative-ai/docs/model-reference/veo-video-generation)
- [Gemini API Docs](https://ai.google.dev/docs)
- [Gradio Documentation](https://www.gradio.app/docs/)
- [Hugging Face Spaces](https://huggingface.co/docs/hub/spaces)
