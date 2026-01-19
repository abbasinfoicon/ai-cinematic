# AI Providers Integration

This module provides a flexible system for integrating multiple AI providers for character generation, image generation, voice generation, and story generation.

## Supported Providers

### 1. Google Gemini
- **Story Generation**: ✅
- **Character Generation**: ✅
- **Image Generation**: ⚠️ (Requires Imagen API integration)
- **Voice Generation**: ❌

**Setup:**
```bash
export GEMINI_API_KEY=your_api_key
export AI_STORY_PROVIDER=gemini
export AI_CHARACTER_PROVIDER=gemini
```

### 2. OpenAI (ChatGPT)
- **Story Generation**: ✅
- **Character Generation**: ✅
- **Image Generation**: ✅ (DALL-E)
- **Voice Generation**: ✅ (TTS)

**Setup:**
```bash
export OPENAI_API_KEY=your_api_key
export AI_STORY_PROVIDER=openai
export AI_IMAGE_PROVIDER=openai
export AI_VOICE_PROVIDER=openai
export AI_CHARACTER_PROVIDER=openai
```

### 3. Flowise
- **Story Generation**: ✅
- **Character Generation**: ✅
- **Image Generation**: ✅ (via workflow)
- **Voice Generation**: ✅ (via workflow)

**Setup:**
```bash
export FLOWISE_API_URL=http://localhost:3000
export FLOWISE_API_KEY=your_api_key
export FLOWISE_STORY_WORKFLOW_ID=your_workflow_id
export FLOWISE_IMAGE_WORKFLOW_ID=your_workflow_id
export FLOWISE_VOICE_WORKFLOW_ID=your_workflow_id
export AI_STORY_PROVIDER=flowise
export AI_IMAGE_PROVIDER=flowise
export AI_VOICE_PROVIDER=flowise
```

## Configuration

Set environment variables or create a `.env` file in the `backend/` directory:

```env
# Choose providers
AI_STORY_PROVIDER=gemini
AI_IMAGE_PROVIDER=openai
AI_VOICE_PROVIDER=openai
AI_CHARACTER_PROVIDER=gemini

# API Keys
GEMINI_API_KEY=your_key
OPENAI_API_KEY=your_key
FLOWISE_API_URL=http://localhost:3000
FLOWISE_API_KEY=your_key
```

## Usage

The system automatically uses configured providers. If no provider is configured or API calls fail, it falls back to placeholder generation.

## Adding New Providers

1. Create a new file in `backend/services/ai_providers/`
2. Implement the base classes from `base.py`
3. Add provider to `factory.py`
4. Update `.env.example` with new configuration

## Example: Adding Stable Diffusion

```python
# backend/services/ai_providers/stablediffusion.py
from .base import BaseImageGenerator

class StableDiffusionImageGenerator(BaseImageGenerator):
    async def generate_character_image(...):
        # Implement Stable Diffusion integration
        pass
```

Then add to factory:
```python
elif provider == "stablediffusion":
    return StableDiffusionImageGenerator()
```
