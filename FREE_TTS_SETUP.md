# Free TTS Setup Guide

The system now uses **FREE TTS by default** - no API keys or paid services required!

## Quick Setup

### Option 1: Edge TTS (Recommended) ⭐

**Best quality, completely free, no API keys**

```bash
cd backend
pip install edge-tts
```

**That's it!** The system will automatically use Edge TTS for all voice generation.

### Option 2: Google TTS (gTTS)

**Free, requires internet**

```bash
cd backend
pip install gtts
```

### Option 3: pyttsx3 (Offline)

**Completely offline, no internet required**

```bash
cd backend
pip install pyttsx3
```

## How It Works

The system automatically detects and uses the best available free TTS:

1. **Edge TTS** (if installed) - Best quality
2. **gTTS** (if Edge TTS not available)
3. **pyttsx3** (if others not available)
4. **Silent placeholder** (if none installed)

## Voice Types Supported

All free TTS providers support these voice types:

- `neutral` - Neutral voice (default)
- `deep_male` - Deep male voice
- `soft_female` - Soft female voice
- `male` - Male voice
- `female` - Female voice
- `narrator` - Narrator voice

## Comparison

| Provider | Quality | Speed | Internet | API Key | Cost |
|----------|---------|-------|----------|---------|------|
| **Edge TTS** | ⭐⭐⭐⭐⭐ | Fast | Required | ❌ None | 💰 Free |
| **gTTS** | ⭐⭐⭐⭐ | Fast | Required | ❌ None | 💰 Free |
| **pyttsx3** | ⭐⭐⭐ | Medium | ❌ Offline | ❌ None | 💰 Free |
| OpenAI TTS | ⭐⭐⭐⭐⭐ | Fast | Required | ✅ Required | 💰 Paid |

## Remove Paid TTS (Optional)

If you want to completely remove OpenAI TTS:

1. **Don't set** `AI_VOICE_PROVIDER=openai` in `.env`
2. **Don't set** `OPENAI_API_KEY` (or remove it)
3. The system will automatically use free TTS

## Configuration

### Use Free TTS (Default)

No configuration needed! Just install edge-tts:

```bash
pip install edge-tts
```

### Use Paid OpenAI TTS (Optional)

Only if you explicitly want OpenAI TTS:

```env
AI_VOICE_PROVIDER=openai
OPENAI_API_KEY=your_key
```

**Note**: Free TTS is used by default even if OpenAI is configured, unless you explicitly set `AI_VOICE_PROVIDER=openai`.

## Testing

After installing edge-tts, restart your backend:

```bash
cd backend
python run.py
```

Generate a story and check the logs. You should see:

```
Using free TTS: EdgeTTSGenerator
Generating voice using free TTS: EdgeTTSGenerator
```

## Troubleshooting

### "edge-tts not installed"

**Solution**: Install edge-tts
```bash
pip install edge-tts
```

### "No free TTS available"

**Solution**: Install at least one free TTS:
```bash
pip install edge-tts  # Recommended
# OR
pip install gtts
# OR
pip install pyttsx3
```

### Still using OpenAI TTS

**Check**: Make sure `AI_VOICE_PROVIDER` is not set to `openai` in `.env`

**Solution**: Remove or comment out:
```env
# AI_VOICE_PROVIDER=openai  # Commented out - using free TTS
```

## Edge TTS Voices

Edge TTS supports many voices. Common ones:

- `en-US-JennyNeural` - Neutral female (default)
- `en-US-GuyNeural` - Deep male
- `en-US-AriaNeural` - Soft female
- `en-US-ChristopherNeural` - Narrator
- `en-US-BrianNeural` - Male voice

See all voices: https://github.com/rany2/edge-tts#list-voices

## Benefits of Free TTS

✅ **No API keys** - Works immediately  
✅ **No costs** - Completely free  
✅ **High quality** - Edge TTS is very good  
✅ **No quotas** - Generate unlimited voices  
✅ **Fast** - Quick generation  
✅ **Privacy** - No data sent to paid services  

## Next Steps

1. Install edge-tts: `pip install edge-tts`
2. Restart backend
3. Generate a story - voices will be free!

No more quota errors! 🎉
