# Google Veo + Hugging Face + Gradio Integration

Complete integration of Google Veo video generation with Hugging Face Spaces and Gradio UI.

## 🎯 What's Been Added

### 1. **Google Veo Service** (`backend/services/veo_generator.py`)
- ✅ Text-to-Video generation
- ✅ Image-to-Video generation
- ✅ Video extension
- ✅ Reference image support
- ✅ Multiple Veo models (Veo 2.0, 3.0, 3.1)
- ✅ Fallback to FFmpeg if API unavailable

### 2. **Gradio UI** (`backend/gradio_app.py`)
- ✅ Clean, Flow-like interface
- ✅ Three tabs:
  - Google Veo Text-to-Video
  - Flow-Style Storytelling
  - Image-to-Video
- ✅ Real-time video preview
- ✅ Progress tracking
- ✅ Error handling

### 3. **REST API** (`backend/api/veo.py`)
- ✅ `POST /api/veo/text-to-video` - Generate from text
- ✅ `POST /api/veo/image-to-video` - Generate from image
- ✅ `POST /api/veo/extend-video` - Extend video
- ✅ `GET /api/veo/models` - List models

### 4. **Hugging Face Spaces Support**
- ✅ `app.py` - Main entry point for Spaces
- ✅ Deployment configuration
- ✅ Secrets management
- ✅ Requirements setup

## 🚀 Quick Start

### 1. Install Dependencies

```bash
cd backend
pip install -r requirements.txt
```

New packages:
- `gradio>=4.0.0`
- `google-generativeai>=0.3.0`
- `google-cloud-aiplatform>=1.38.0` (optional)

### 2. Set Up API Key

Create `backend/.env`:
```bash
GEMINI_API_KEY=your_gemini_api_key_here
```

Get API key from: https://makersuite.google.com/app/apikey

### 3. Run Gradio UI

```bash
# From project root
python app.py

# Or from backend
cd backend
python gradio_app.py
```

Access at: **http://localhost:7860**

### 4. Use REST API

```bash
# Start FastAPI backend
cd backend
python run.py

# Test Veo endpoint
curl -X POST http://localhost:8000/api/veo/text-to-video \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "A beautiful sunset",
    "duration": 10,
    "resolution": "1080p"
  }'
```

## 📦 Hugging Face Spaces Deployment

### Step 1: Create Space

1. Go to https://huggingface.co/spaces
2. Click "Create new Space"
3. Choose "Gradio" SDK
4. Name: `your-username/ai-cinematic-veo`

### Step 2: Upload Files

Upload these files to your Space:
- `app.py` (root)
- `backend/` directory (entire folder)
- `requirements.txt` (create in root)

### Step 3: Set Secrets

1. Go to Space Settings → Secrets
2. Add `GEMINI_API_KEY` with your API key
3. Optionally add:
   - `GCP_PROJECT_ID`
   - `GCP_LOCATION`
   - `VEO_MODEL`

### Step 4: Create Requirements

Create `requirements.txt` in root:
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

### Step 5: Create Space README

Create `README.md` in Space root:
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

## 🎨 Features

### Google Veo Text-to-Video

```python
from services.veo_generator import VeoGenerator

veo = VeoGenerator()

result = await veo.text_to_video(
    prompt="A farmer's struggle during drought",
    duration=10,
    resolution="1080p",
    aspect_ratio="16:9",
    style="cinematic",
    reference_images=["path/to/image.jpg"],
    negative_prompt="blurry, low quality"
)
```

### Image-to-Video

```python
result = await veo.image_to_video(
    image_path="character.jpg",
    prompt="Animate with slow camera movement",
    duration=10
)
```

### Video Extension

```python
result = await veo.extend_video(
    video_path="existing_video.mp4",
    prompt="Continue the scene",
    duration=5
)
```

## 🔧 Configuration

### Environment Variables

```bash
# Required
GEMINI_API_KEY=your_api_key

# Optional
GCP_PROJECT_ID=your_project_id
GCP_LOCATION=us-central1
VEO_MODEL=veo-3.0-generate-001
PORT=7860
GRADIO_SHARE=false
```

### Available Veo Models

- `veo-2.0-generate-001` - Veo 2.0
- `veo-3.0-generate-001` - Veo 3.0 (default)
- `veo-3.0-fast-generate-001` - Veo 3.0 Fast
- `veo-3.1-generate-001` - Veo 3.1 Preview

## 🎬 Integration with Existing System

The Veo integration works seamlessly with existing features:

- ✅ **Flow Pipeline** - Uses Veo for scene generation
- ✅ **Character Consistency** - Reference images work with Veo
- ✅ **Video Storage** - Videos saved to `media/videos/veo/`
- ✅ **API Endpoints** - Integrated with FastAPI backend
- ✅ **Fallback** - Uses FFmpeg if Veo unavailable

## 📊 Architecture

```
┌─────────────────┐
│   Gradio UI     │  ← User Interface
└────────┬────────┘
         │
┌────────▼────────┐
│  FastAPI Backend│  ← REST API
└────────┬────────┘
         │
┌────────▼────────┐
│  VeoGenerator   │  ← Google Veo Service
└────────┬────────┘
         │
┌────────▼────────┐
│  Gemini API     │  ← Google Veo API
└─────────────────┘
```

## 🐛 Troubleshooting

### Error: "GEMINI_API_KEY not set"
- Set API key in `.env` file
- Or export: `export GEMINI_API_KEY=your_key`

### Error: "Veo API error"
- Check API key is valid
- Verify model availability
- System falls back to FFmpeg automatically

### Gradio UI not loading
- Check port 7860 is available
- Try: `PORT=7861 python app.py`

### Video generation fails
- Check internet connection
- Verify API quota
- Check logs for detailed errors

## 💰 Cost Considerations

- **Veo API**: Pay-per-use (check Google Cloud pricing)
- **Fast models**: Lower cost, faster
- **High-quality**: Higher cost, better quality
- **Fallback**: Free (FFmpeg + AI images)

## 📚 Documentation

- **Setup Guide**: `VEO_SETUP.md`
- **Gradio Guide**: `README_GRADIO.md`
- **API Docs**: See `backend/api/veo.py`

## 🎯 Next Steps

1. ✅ Veo integration complete
2. ✅ Gradio UI created
3. ✅ Hugging Face Spaces ready
4. 🔄 Deploy to Spaces
5. 🔄 Customize UI
6. 🔄 Add authentication
7. 🔄 Monitor usage

## 🔗 Resources

- [Google Veo Docs](https://cloud.google.com/vertex-ai/generative-ai/docs/model-reference/veo-video-generation)
- [Gemini API](https://ai.google.dev/docs)
- [Gradio Docs](https://www.gradio.app/docs/)
- [Hugging Face Spaces](https://huggingface.co/docs/hub/spaces)

---

**Your project now has Google Veo + Hugging Face + Gradio integration!** 🎉
