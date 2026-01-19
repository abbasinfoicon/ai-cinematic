# Gradio UI for Google Veo Video Generation

This project includes a Gradio interface for Google Veo video generation, providing a clean, Flow-like UI for creating cinematic videos.

## Features

- **Google Veo Text-to-Video**: Generate videos directly from text prompts
- **Image-to-Video**: Animate reference images
- **Flow-Style Storytelling**: Create full cinematic stories with character consistency
- **Clean UI**: Minimal, prompt-first interface inspired by Google Flow

## Quick Start

### Local Development

1. **Install dependencies:**
```bash
cd backend
pip install -r requirements.txt
```

2. **Set up environment variables:**
```bash
# Create .env file
GEMINI_API_KEY=your_gemini_api_key
# Optional:
GCP_PROJECT_ID=your_gcp_project_id
GCP_LOCATION=us-central1
VEO_MODEL=veo-3.0-generate-001
```

3. **Run Gradio app:**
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

4. **Access UI:**
   - Local: http://localhost:7860
   - Network: http://0.0.0.0:7860

## Hugging Face Spaces Deployment

### Option 1: Deploy via Hugging Face Spaces

1. **Create a new Space:**
   - Go to https://huggingface.co/spaces
   - Click "Create new Space"
   - Choose "Gradio" SDK
   - Name it (e.g., `your-username/ai-cinematic-veo`)

2. **Upload files:**
   - Upload `app.py` (root)
   - Upload `backend/` directory
   - Upload `requirements.txt` (or create one in root)

3. **Set secrets:**
   - Go to Space Settings → Secrets
   - Add `GEMINI_API_KEY` with your API key
   - Optionally add `GCP_PROJECT_ID`, `GCP_LOCATION`

4. **Create `requirements.txt` in root:**
```txt
gradio>=4.0.0
fastapi>=0.115.0
uvicorn[standard]>=0.32.0
aiohttp>=3.9.0
google-generativeai>=0.3.0
Pillow>=10.4.0
numpy>=2.0.0
edge-tts>=6.1.0
```

5. **Create `README.md` for Space:**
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

### Option 2: Use Docker

Create `Dockerfile`:
```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 7860

CMD ["python", "app.py"]
```

## API Endpoints

The backend also provides REST API endpoints:

- `POST /api/veo/text-to-video` - Generate video from text
- `POST /api/veo/image-to-video` - Generate video from image
- `POST /api/veo/extend-video` - Extend existing video
- `GET /api/veo/models` - List available Veo models

## Configuration

### Environment Variables

```bash
# Required
GEMINI_API_KEY=your_gemini_api_key

# Optional
GCP_PROJECT_ID=your_project_id
GCP_LOCATION=us-central1
VEO_MODEL=veo-3.0-generate-001
PORT=7860
GRADIO_SHARE=false
```

### Veo Models

Available models:
- `veo-2.0-generate-001` - Veo 2.0
- `veo-3.0-generate-001` - Veo 3.0 (default)
- `veo-3.0-fast-generate-001` - Veo 3.0 Fast
- `veo-3.1-generate-001` - Veo 3.1 Preview

## Usage Examples

### Text-to-Video

```python
from services.veo_generator import VeoGenerator

veo = VeoGenerator()

result = await veo.text_to_video(
    prompt="A farmer's struggle during drought",
    duration=10,
    resolution="1080p",
    aspect_ratio="16:9",
    style="cinematic"
)

print(result["videoUrl"])
```

### Image-to-Video

```python
result = await veo.image_to_video(
    image_path="path/to/image.jpg",
    prompt="Animate with slow camera movement",
    duration=10
)
```

### Flow-Style Storytelling

```python
from services.flow_video_pipeline import FlowVideoPipeline

pipeline = FlowVideoPipeline()

result = await pipeline.process_prompt(
    prompt="A farmer's struggle during drought...",
    genre="cinematic",
    mood="melancholic",
    style="cinematic",
    target_duration_minutes=20
)
```

## Troubleshooting

### Veo API Errors

If Veo API is unavailable or returns errors, the system automatically falls back to FFmpeg-based generation using AI-generated images.

### Missing API Key

Set `GEMINI_API_KEY` in your environment variables or `.env` file.

### Port Already in Use

Change the port:
```bash
PORT=7861 python app.py
```

## Integration with Existing System

The Gradio UI integrates seamlessly with the existing FastAPI backend:

- Uses same `VeoGenerator` service
- Shares same video storage (`media/videos/veo/`)
- Compatible with Flow pipeline
- Supports all existing features

## Next Steps

1. **Deploy to Hugging Face Spaces** for easy sharing
2. **Add more Veo features** (video extension, object insertion)
3. **Customize UI** to match your brand
4. **Add authentication** for production use
5. **Monitor usage** and API costs

## Resources

- [Google Veo Documentation](https://cloud.google.com/vertex-ai/generative-ai/docs/model-reference/veo-video-generation)
- [Gradio Documentation](https://www.gradio.app/docs/)
- [Hugging Face Spaces](https://huggingface.co/docs/hub/spaces)
