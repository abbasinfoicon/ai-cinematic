# Quick Start Guide

## Prerequisites

1. **Node.js** (v18 or higher)
2. **Python** (v3.9 or higher)
3. **FFmpeg** (must be installed and in PATH)
4. **Git**

## Installation Steps

### 1. Install Frontend Dependencies

```bash
npm install
```

### 2. Install Backend Dependencies

```bash
cd backend
python -m venv venv

# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate

pip install -r requirements.txt
```

### 3. Install FFmpeg

**Windows:**
- Download from https://ffmpeg.org/download.html
- Extract and add `bin` folder to PATH

**Linux:**
```bash
sudo apt install ffmpeg
```

**Mac:**
```bash
brew install ffmpeg
```

### 4. (Optional) Install Coqui TTS

**Note:** TTS requires Python 3.9-3.11 (does not support Python 3.12+). If you're using Python 3.13, skip this step. The app will work without TTS but videos will be silent.

For voice generation (Python 3.9-3.11 only):
```bash
pip install TTS
```

**Alternative:** If you're using Python 3.13, the app will create silent placeholder audio files. You can:
- Use Python 3.11 in a separate virtual environment for TTS
- Wait for TTS to support newer Python versions
- Use the app without TTS (videos will render but be silent)

## Running the Application

### Terminal 1 - Backend

```bash
cd backend
python run.py

```

Backend will run on `http://localhost:8000`

### Terminal 2 - Frontend

```bash
npm run dev
```

Frontend will run on `http://localhost:3000`

## First Steps

1. **Open** `http://localhost:3000` in your browser
2. **Create Characters**: Go to `/characters` and create characters with reference images
3. **Generate Story**: Go to `/create` and generate a story
4. **Render Video**: Go to `/preview/[id]` and start rendering

## Troubleshooting

### FFmpeg not found
- Ensure FFmpeg is installed and in your PATH
- Test with: `ffmpeg -version`

### Backend won't start
- Check Python version: `python --version`
- Ensure virtual environment is activated
- Install dependencies: `pip install -r requirements.txt`

### Frontend won't start
- Check Node version: `node --version`
- Clear cache: `rm -rf .next node_modules && npm install`

### CORS errors
- Ensure backend is running on port 8000
- Check `next.config.js` rewrites configuration

## Project Structure

```
ai-cinematic/
├── app/              # Next.js pages
├── components/       # React components
├── lib/              # Utilities & API client
├── store/            # Zustand state
├── types/            # TypeScript types
├── backend/          # FastAPI backend
│   ├── api/          # API routes
│   ├── services/     # Business logic
│   └── utils/        # FFmpeg utilities
└── media/            # Generated files
```

## Next Steps

- Integrate local LLM for story generation (Ollama, LlamaCpp)
- Configure Coqui TTS models
- Customize video effects in `backend/utils/ffmpeg.py`
- Add authentication if needed
- Deploy to production

## Support

For issues or questions, check the main README.md file.
