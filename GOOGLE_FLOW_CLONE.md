# Google Flow Clone - Complete Implementation

## 🎯 Product Vision

A web platform with the **SAME USER FLOW and EXPERIENCE as Google Labs "Flow"**, built using Next.js and Python FastAPI. Focuses on text-to-video cinematic storytelling with strong visual consistency and realistic character voices.

## ✨ Key Features (Matching Google Flow)

### 1. **Flow-Like UI** ✅

**Main Page (`app/page.tsx`):**
- ✅ Large, centered prompt input
- ✅ Minimal UI - no clutter
- ✅ Clean typography
- ✅ Neutral color palette (gray, black, white)
- ✅ Progressive disclosure (collapsed advanced options)
- ✅ Single clean screen

**User Experience:**
- ✅ Prompt-first interaction
- ✅ Optional controls hidden by default
- ✅ Smooth animations
- ✅ Real-time preview feeling

### 2. **Prompt Interpreter** ✅

**Service (`backend/services/prompt_interpreter.py`):**
- ✅ Converts text → structured JSON (invisible to user)
- ✅ Extracts characters automatically
- ✅ Detects scenes and dialogue
- ✅ Detects mood, pacing, genre
- ✅ Works like Flow's interpretation step

### 3. **Character Identity Lock** ✅

**System (`backend/services/character_identity_lock.py`):**
- ✅ **Single master reference image** per character
- ✅ **Fixed voice profile** per character
- ✅ **Never regenerates** character appearance
- ✅ **Persists** across entire video
- ✅ Automatic (no user micromanagement)

### 4. **Same-Frame Video Generation** ✅

**Rules (Like Flow):**
- ✅ NO face regeneration per scene
- ✅ Image-to-video animation only
- ✅ Camera movements: zoom, pan, push
- ✅ Lighting changes (color grading)
- ✅ Film grain effects
- ✅ Frame feels alive but consistent

### 5. **Realistic Voices** ✅

**Implementation:**
- ✅ Free TTS (Edge TTS) by default
- ✅ One fixed voice per character
- ✅ Emotion-aware generation
- ✅ Human-like, cinematic quality
- ✅ No robotic tone

### 6. **Preview → Refine Loop** ✅

**Interface (`app/flow/preview/[id]/page.tsx`):**
- ✅ Clean video preview
- ✅ Edit text button
- ✅ Refine with changes
- ✅ Fast iteration
- ✅ Progress tracking

## 🧭 Complete User Flow

### Step 1: Input (Single Prompt Experience)

```
User lands on clean screen
    ↓
Large text area: "Describe the video you want to create..."
    ↓
User enters story/concept/dialogue
    ↓
Optional controls (collapsed): Genre, Mood, Length, Style
    ↓
Click "Create Video"
```

### Step 2: Interpretation (Behind the Scenes - Invisible)

```
System parses text
    ↓
Detects characters (names, roles, descriptions)
    ↓
Detects scenes (what happens, when, where)
    ↓
Detects dialogue (who says what, emotion)
    ↓
Detects mood, pacing, genre
    ↓
Converts to structured JSON
```

### Step 3: Character Consistency (Automatic)

```
For each detected character:
    ↓
Generate master reference image (ONCE)
    ↓
Assign fixed voice profile
    ↓
Lock character identity
    ↓
Character persists across entire video
```

### Step 4: Video Generation (Same-Frame)

```
For each scene:
    ↓
Use master reference image (NO regeneration)
    ↓
Apply camera movement (zoom, pan, push)
    ↓
Apply lighting changes (color grading)
    ↓
Add film grain effects
    ↓
Create scene video (8-12 seconds)
    ↓
Combine all scenes
    ↓
Add voices and narration
    ↓
Final cinematic video
```

### Step 5: Preview & Refine

```
Video preview appears
    ↓
User can:
    - Edit text
    - Change mood
    - Adjust pacing
    - Re-generate video
    ↓
Characters remain locked
    ↓
Fast iteration loop
```

## 🏗️ Architecture

### Frontend Structure

```
app/
├── page.tsx                    # Flow-like main page (prompt-first)
├── flow/
│   └── preview/[id]/
│       └── page.tsx           # Preview/refine interface
└── ...
```

### Backend Structure

```
backend/
├── services/
│   ├── prompt_interpreter.py      # Text → JSON conversion
│   ├── character_identity_lock.py # Character consistency
│   ├── flow_video_pipeline.py     # Main pipeline
│   ├── cinematic_video_engine.py  # Video generation
│   ├── free_tts.py                # Free voice generation
│   └── free_image_generator.py    # Free image generation
├── api/
│   └── flow_pipeline.py           # Flow API endpoints
└── ...
```

## 🎬 Video Pipeline

```
User Prompt
    ↓
Prompt Interpreter
    ├─ Extract characters
    ├─ Extract scenes
    ├─ Extract dialogue
    └─ Detect mood/pacing
    ↓
Character Identity Lock
    ├─ Generate master images (once)
    ├─ Assign voice profiles
    └─ Lock identities
    ↓
Video Generation
    ├─ Use locked images (same-frame)
    ├─ Apply camera movements
    ├─ Add lighting/color grading
    ├─ Generate voices
    └─ Combine scenes
    ↓
Final Cinematic Video
```

## 🔐 Character Consistency Guarantee

**How It Works:**

1. **First Detection:**
   - Character appears in prompt
   - Master reference image generated (ONCE)
   - Voice profile assigned
   - Identity locked

2. **All Subsequent Scenes:**
   - Same master image reused
   - Same voice profile
   - NO regeneration
   - Visual consistency maintained

3. **Refinement:**
   - Characters remain locked
   - Only story/scenes change
   - Visual consistency preserved

## 🎨 UI Design (Flow-Inspired)

### Main Page
- **Large prompt input** (centered, prominent)
- **Minimal buttons** (just "Create Video")
- **Collapsed options** (genre, mood, length, style)
- **Clean typography** (light fonts, readable)
- **Neutral colors** (gray, black, white)
- **No clutter** (no dashboards, no complex menus)

### Preview Page
- **Large video player** (centered)
- **Edit button** (prominent but subtle)
- **Refine section** (collapsed by default)
- **Progress indicator** (minimal, clean)
- **Download button** (when ready)

## 📡 API Endpoints

### Flow Pipeline

- `POST /api/flow/create` - Create video from prompt
  ```json
  {
    "prompt": "Your story text...",
    "genre": "cinematic",
    "mood": "neutral",
    "style": "cinematic",
    "targetDurationMinutes": 20
  }
  ```

- `POST /api/flow/refine/{project_id}` - Refine video
  ```json
  {
    "text": "Edited story text...",
    "mood": "melancholic"
  }
  ```

- `GET /api/flow/project/{project_id}` - Get project status

## 🚀 Quick Start

### 1. Start Backend

```bash
cd backend
python run.py
```

### 2. Start Frontend

```bash
npm run dev
```

### 3. Create Video

1. Go to http://localhost:3000
2. Enter your story prompt
3. Click "Create Video"
4. Wait for generation
5. Preview and refine

### Example Prompt:

```
A farmer's struggle during drought. The story follows Ramesh, a middle-aged farmer, 
as he faces the worst drought in decades. His crops wither, his family worries, 
but he refuses to give up hope. Through determination and community support, 
he finds a way to survive and rebuild.
```

## 🎯 Comparison with Google Flow

| Feature | Google Flow | Our Implementation |
|---------|-------------|-------------------|
| **Clean UI** | ✅ | ✅ |
| **Prompt-First** | ✅ | ✅ |
| **Progressive Disclosure** | ✅ | ✅ |
| **Character Consistency** | ✅ | ✅ |
| **Same-Frame Animation** | ✅ | ✅ |
| **Preview/Refine Loop** | ✅ | ✅ |
| **Text-to-Video** | ✅ | ✅ |
| **Realistic Voices** | ✅ | ✅ (Free TTS) |
| **Free/Open Source** | ❌ (Paid) | ✅ (Free) |

## 🔧 Configuration

### Free Setup (Recommended)

```env
# Image Generation (Free)
# Uses Hugging Face automatically (no API key needed)

# Voice Generation (Free)
# Uses Edge TTS automatically (no API key needed)

# Story Generation (Free)
AI_STORY_PROVIDER=gemini
GEMINI_API_KEY=your_free_key
```

### Optional Paid Setup

```env
# For best quality images
AI_IMAGE_PROVIDER=openai
OPENAI_API_KEY=your_key
```

## 📝 Key Implementation Details

### Prompt Interpreter

- **AI-Powered**: Uses Gemini/OpenAI to understand text
- **Rule-Based Fallback**: Works even without AI
- **Automatic Extraction**: Characters, scenes, dialogue
- **Mood Detection**: Understands emotional tone
- **Pacing Detection**: Determines story rhythm

### Character Identity Lock

- **Master Image**: Generated once, reused forever
- **Voice Profile**: Fixed per character
- **Lock Flag**: Prevents regeneration
- **Consistency Check**: Verifies identity maintained

### Same-Frame Video

- **No Regeneration**: Uses master images only
- **Animation Only**: Camera movements, lighting
- **Cinematic Effects**: Color grading, film grain
- **Smooth Motion**: 30 FPS, high quality

## 🎬 Result

The system now provides a **Google Flow-like experience** for cinematic video creation:

- ✅ **Simple**: One prompt, one button
- ✅ **Powerful**: Full cinematic video generation
- ✅ **Consistent**: Characters never change
- ✅ **Cinematic**: Professional video quality
- ✅ **Free**: No paid APIs required
- ✅ **Fast**: Quick iteration and refinement

**It feels like Google Flow, but for cinematic storytelling videos!** 🎥
