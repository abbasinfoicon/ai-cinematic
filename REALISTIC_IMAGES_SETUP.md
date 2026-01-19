# Realistic Character Images Setup

## Problem
The system is generating placeholder character images (simple gray shapes) instead of realistic character portraits.

## Solution
Configure OpenAI DALL-E to generate realistic, photorealistic character images.

## Quick Setup

### 1. Get OpenAI API Key
1. Go to https://platform.openai.com/api-keys
2. Create a new API key
3. Add credits to your account (DALL-E costs ~$0.04 per image)

### 2. Configure Backend

Edit `backend/.env` file:

```env
# Set image provider to OpenAI
AI_IMAGE_PROVIDER=openai

# Add your OpenAI API key
OPENAI_API_KEY=sk-your-api-key-here
```

### 3. Restart Backend

```bash
cd backend
python run.py
```

### 4. Test

Generate a new story or create a character. The system will now:
- Use OpenAI DALL-E to generate realistic character portraits
- Create photorealistic images with proper facial features
- Generate images based on character name, age, gender, and role

## What Changed

### Before (Placeholder)
- Simple gray shapes
- Text labels
- No realistic features

### After (OpenAI DALL-E)
- Photorealistic portraits
- Detailed facial features
- Realistic skin texture
- Professional photography style
- Character-specific appearance

## Image Generation Details

The system generates images with prompts like:

```
"A realistic, professional portrait photograph of [Name], a [age] [gender] [role]. 
Professional portrait photography, high quality, 8k resolution, detailed facial 
features, realistic skin texture, natural lighting, cinematic composition, 
character reference photo, no cartoon or illustration style, photorealistic."
```

## Troubleshooting

### Still seeing placeholder images?

1. **Check .env file**:
   ```bash
   cd backend
   cat .env | grep AI_IMAGE_PROVIDER
   cat .env | grep OPENAI_API_KEY
   ```

2. **Check backend logs**:
   Look for messages like:
   - "Using OpenAIImageGenerator for realistic character images" ✅
   - "Using placeholder. Set AI_IMAGE_PROVIDER=openai..." ❌

3. **Verify API key**:
   - Make sure OPENAI_API_KEY is set correctly
   - Check that you have credits in your OpenAI account
   - Test the key: https://platform.openai.com/api-keys

4. **Check errors**:
   - Look for "AI image generation failed" in backend logs
   - Common issues:
     - Invalid API key
     - No credits
     - Rate limit exceeded

### Alternative: Use Flowise

If you prefer Flowise for image generation:

```env
AI_IMAGE_PROVIDER=flowise
FLOWISE_API_URL=http://localhost:3000
FLOWISE_API_KEY=your_key
FLOWISE_IMAGE_WORKFLOW_ID=your_workflow_id
```

## Cost Estimate

- **DALL-E 3**: ~$0.04 per image
- **10 characters**: ~$0.40
- **100 characters**: ~$4.00

## Example Configuration

Complete `.env` setup for realistic images:

```env
# Image Generation (Realistic Characters)
AI_IMAGE_PROVIDER=openai
OPENAI_API_KEY=sk-proj-xxxxxxxxxxxxx

# Story Generation (Free)
AI_STORY_PROVIDER=gemini
GEMINI_API_KEY=your_gemini_key

# Voice Generation (Optional)
AI_VOICE_PROVIDER=openai
```

## Next Steps

1. Configure `.env` with OpenAI API key
2. Restart backend
3. Generate a new story or create characters
4. See realistic character images automatically generated!
