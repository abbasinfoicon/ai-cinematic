from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Literal
import uuid
from datetime import datetime

from services.story_engine import StoryEngine
from services.story_storage import StoryStorage

router = APIRouter()

story_engine = StoryEngine()
story_storage = StoryStorage()


class StoryGenerationRequest(BaseModel):
    topic: str
    genre: str
    length: Literal["short", "long"]


class Dialogue(BaseModel):
    characterId: str
    characterName: str
    text: str
    emotion: str | None = None


class StoryScene(BaseModel):
    id: str
    sceneNumber: int
    description: str
    dialogue: List[Dialogue]
    visualDescription: str
    cameraMovement: str | None = None


class StoryResponse(BaseModel):
    id: str
    title: str
    topic: str
    genre: str
    scenes: List[StoryScene]
    characters: List[str]
    createdAt: str
    updatedAt: str


@router.post("/generate", response_model=StoryResponse)
async def generate_story(request: StoryGenerationRequest):
    """
    Generate a structured story with scenes, dialogues, and characters.
    Returns JSON-structured story data.
    """
    try:
        story_data = await story_engine.generate_story(
            topic=request.topic,
            genre=request.genre,
            length=request.length,
        )

        story_id = str(uuid.uuid4())
        now = datetime.now().isoformat()

        scenes = [
            StoryScene(
                id=str(uuid.uuid4()),
                sceneNumber=idx + 1,
                description=scene["description"],
                dialogue=[
                    Dialogue(
                        characterId=d.get("characterId", ""),
                        characterName=d.get("characterName", ""),
                        text=d["text"],
                        emotion=d.get("emotion"),
                    )
                    for d in scene.get("dialogue", [])
                ],
                visualDescription=scene.get("visualDescription", scene["description"]),
                cameraMovement=scene.get("cameraMovement"),
            )
            for idx, scene in enumerate(story_data["scenes"])
        ]

        story_response = StoryResponse(
            id=story_id,
            title=story_data["title"],
            topic=request.topic,
            genre=request.genre,
            scenes=scenes,
            characters=story_data.get("characters", []),
            createdAt=now,
            updatedAt=now,
        )

        # Save story to storage
        story_dict = story_response.model_dump()
        await story_storage.save_story(story_dict)

        # Create character records if they don't exist
        if hasattr(story_engine, '_pending_characters'):
            from services.character_registry import CharacterRegistry
            
            character_registry = CharacterRegistry()
            for char_info in story_engine._pending_characters:
                existing = await character_registry.get_character(char_info["id"])
                if not existing:
                    char_data = {
                        "id": char_info["id"],
                        "name": char_info["name"],
                        "gender": char_info["gender"],
                        "ageGroup": char_info["ageGroup"],
                        "role": char_info["role"],
                        "voiceType": "neutral",
                        "locked": False,
                        "createdAt": datetime.now().isoformat(),
                    }
                    await character_registry.save_character(char_data)
                    print(f"Created character record: {char_info['name']} ({char_info['id']})")
            
            # Clear pending characters
            story_engine._pending_characters = []

        return story_response
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to generate story: {str(e)}")


@router.get("/{story_id}", response_model=StoryResponse)
async def get_story(story_id: str):
    """Get a specific story"""
    story = await story_storage.get_story(story_id)
    if not story:
        raise HTTPException(status_code=404, detail="Story not found")
    return StoryResponse(**story)
