# AI Providers Setup Guide

This guide explains how to configure and use different AI providers for automatic character, image, voice, and story generation.

## Supported Providers

### 1. Google Gemini ⭐ (Recommended - Free tier available)
- ✅ Story Generation
- ✅ Character Generation  
- ⚠️ Image Generation (requires Imagen API)
- ❌ Voice Generation

**Free tier:** 60 requests/minute

### 2. OpenAI (ChatGPT) 💰 (Paid but high quality)
- ✅ Story Generation
- ✅ Character Generation
- ✅ Image Generation (DALL-E)
- ✅ Voice Generation (TTS)

**Pricing:** Pay per use

### 3. Flowise (Optional - Self-hosted)
- ✅ Story Generation (via workflow)
- ✅ Character Generation (via workflow)
- ✅ Image Generation (via workflow)
- ✅ Voice Generation (via workflow)

**Note:** Requires local installation and workflow setup

## Quick Setup (Recommended: Gemini + OpenAI)

### 1. Create `.env` file in `backend/` directory

```bash
cd backend
# Create .env file (copy from .env.example if it exists)
```

### 2. Configure Providers (Example: Gemini for stories, OpenAI for images/voices)

Edit `backend/.env`:

```env
# Choose which providers to use
AI_STORY_PROVIDER=gemini          # Use Gemini for stories (free)
AI_IMAGE_PROVIDER=openai          # Use OpenAI DALL-E for images
AI_VOICE_PROVIDER=openai          # Use OpenAI TTS for voices
AI_CHARACTER_PROVIDER=gemini      # Use Gemini for character details

# Gemini API Key (FREE - Get at https://makersuite.google.com/app/apikey)
GEMINI_API_KEY=your_gemini_api_key_here

# OpenAI API Key (PAID - Get at https://platform.openai.com/api-keys)
OPENAI_API_KEY=your_openai_api_key_here

# Flowise Configuration (OPTIONAL - Only if using Flowise)
# FLOWISE_API_URL=http://localhost:3000
# FLOWISE_API_KEY=your_flowise_api_key_here
```

### 3. Get API Keys

#### Gemini (FREE) ⭐ Recommended
1. Go to https://makersuite.google.com/app/apikey
2. Click "Create API Key"
3. Copy the key
4. Add to `.env`: 
   ```env
   GEMINI_API_KEY=your_key_here
   GEMINI_MODEL=gemini-1.5-flash  # or gemini-1.5-pro for better quality
   ```

**Note**: The system uses `gemini-1.5-flash` by default (faster, free). You can set `GEMINI_MODEL=gemini-1.5-pro` for better quality.

#### OpenAI (PAID)
1. Go to https://platform.openai.com/api-keys
2. Create API key
3. Add credits to your account
4. Add to `.env`: `OPENAI_API_KEY=your_key_here`

#### Flowise (OPTIONAL - Self-hosted)
**⚠️ Flowise is optional and can be skipped.** Use Gemini + OpenAI instead for a simpler setup.

If you want to use Flowise:
```bash
# Option 1: Use npx (recommended - no global install needed)
npx flowise start

# Option 2: Global install + fix missing dependency
npm install -g flowise --force
cd C:\Users\<your-username>\AppData\Roaming\npm\node_modules\flowise
npm install turndown --save
flowise start

# Option 3: Local project install
npm init -y
npm install flowise
npx flowise start
```

**If you get "Cannot find module 'turndown'" error:**
```bash
# Fix it by installing the missing dependency:
cd C:\Users\<your-username>\AppData\Roaming\npm\node_modules\flowise
npm install turndown --save
```

Then:
1. Open Flowise UI (usually http://localhost:3000)
2. Create workflows for story/image/voice generation
3. Get workflow IDs from Flowise UI
4. Add to `.env`

**Note:** If Flowise gives you trouble, just skip it and use Gemini + OpenAI. The system works perfectly without Flowise.

### 4. Install Python Dependencies

```bash
cd backend
pip install aiohttp python-dotenv
```

### 5. Restart Backend

```bash
cd backend
python run.py
```

## Usage Examples

### Example 1: Free Setup (Gemini only)
```env
AI_STORY_PROVIDER=gemini
AI_CHARACTER_PROVIDER=gemini
AI_IMAGE_PROVIDER=placeholder    # Uses placeholder images
AI_VOICE_PROVIDER=placeholder    # Uses silent audio
GEMINI_API_KEY=your_key
```

### Example 2: Premium Setup (Gemini + OpenAI)
```env
AI_STORY_PROVIDER=gemini
AI_CHARACTER_PROVIDER=gemini
AI_IMAGE_PROVIDER=openai         # DALL-E for images
AI_VOICE_PROVIDER=openai         # OpenAI TTS for voices
GEMINI_API_KEY=your_key
OPENAI_API_KEY=your_key
```

### Example 3: All OpenAI
```env
AI_STORY_PROVIDER=openai
AI_CHARACTER_PROVIDER=openai
AI_IMAGE_PROVIDER=openai
AI_VOICE_PROVIDER=openai
OPENAI_API_KEY=your_key
```

## How It Works

Once configured, the system automatically:

1. **Generate Stories** using the configured provider (Gemini/OpenAI/Flowise)
2. **Generate Character Images** when characters don't have images (OpenAI DALL-E or placeholder)
3. **Generate Voices** for character dialogues (OpenAI TTS or placeholder)
4. **Generate Character Details** when characters are missing (Gemini/OpenAI)

## Mix and Match

You can use different providers for different tasks:

```env
AI_STORY_PROVIDER=gemini      # Free story generation
AI_IMAGE_PROVIDER=openai      # Paid but high-quality images
AI_VOICE_PROVIDER=openai      # Paid but realistic voices
AI_CHARACTER_PROVIDER=gemini  # Free character details
```

## Fallback Behavior

If a provider fails or isn't configured:
- ✅ Falls back to placeholder generation
- ✅ System continues to work (with placeholder content)
- ✅ Errors are logged but don't break the system
- ✅ You can still use the app without any API keys

## Testing Your Configuration

### Check Provider Status
```bash
curl http://localhost:8000/api/ai/status
```

### Test Story Generation
```bash
curl -X POST http://localhost:8000/api/story/generate \
  -H "Content-Type: application/json" \
  -d '{"topic": "test", "genre": "adventure", "length": "short"}'
```

### Check Backend Logs
When you generate a story or render a video, check backend console for:
- Which provider is being used
- Any API errors
- Fallback messages

## Troubleshooting

### Flowise Installation Issues
- **Problem**: Module not found errors
- **Solution**: Use `npx flowise start` instead, or skip Flowise and use Gemini/OpenAI

### Provider Not Working?
1. Check API keys in `.env` file
2. Verify keys are valid (test in provider's dashboard)
3. Check backend logs for specific errors
4. Ensure `.env` file is in `backend/` directory

### Falling Back to Placeholder?
- Check backend console logs for errors
- Verify API keys are set correctly
- Check internet connection
- Verify API quotas/limits

### Want to Disable a Provider?
Set it to `placeholder` in `.env`:
```env
AI_IMAGE_PROVIDER=placeholder  # Will use placeholder images
```

## Cost Considerations

- **Gemini**: Free tier available (60 req/min)
- **OpenAI**: Pay per use (~$0.01-0.10 per image, ~$0.015 per 1K tokens)
- **Flowise**: Free (self-hosted, uses your own models)

## Recommended Setup

**For Free Usage:**
```env
AI_STORY_PROVIDER=gemini
AI_CHARACTER_PROVIDER=gemini
AI_IMAGE_PROVIDER=placeholder
AI_VOICE_PROVIDER=placeholder
GEMINI_API_KEY=your_key
```

**For Best Quality:**
```env
AI_STORY_PROVIDER=gemini
AI_CHARACTER_PROVIDER=gemini
AI_IMAGE_PROVIDER=openai
AI_VOICE_PROVIDER=openai
GEMINI_API_KEY=your_key
OPENAI_API_KEY=your_key
```

## Next Steps

1. Get Gemini API key (free)
2. Optionally get OpenAI API key (paid)
3. Configure `.env` file
4. Restart backend
5. Generate a story and see AI in action!
