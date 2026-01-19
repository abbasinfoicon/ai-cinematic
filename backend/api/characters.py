from fastapi import APIRouter, HTTPException, UploadFile, File
from pydantic import BaseModel
from typing import Optional, List
import uuid
from datetime import datetime
import os
import shutil

from services.character_registry import CharacterRegistry

router = APIRouter()
character_registry = CharacterRegistry()


class CharacterCreate(BaseModel):
    name: str
    gender: str
    ageGroup: str
    role: str
    voiceType: str
    locked: bool = False


class CharacterUpdate(BaseModel):
    name: Optional[str] = None
    gender: Optional[str] = None
    ageGroup: Optional[str] = None
    role: Optional[str] = None
    voiceType: Optional[str] = None
    locked: Optional[bool] = None


class CharacterResponse(BaseModel):
    id: str
    name: str
    gender: str
    ageGroup: str
    role: str
    voiceType: str
    referenceImageUrl: Optional[str] = None
    locked: bool
    createdAt: str


@router.get("/", response_model=List[CharacterResponse])
async def get_characters():
    """Get all characters"""
    characters = await character_registry.get_all_characters()
    return [
        CharacterResponse(
            id=c["id"],
            name=c["name"],
            gender=c["gender"],
            ageGroup=c["ageGroup"],
            role=c["role"],
            voiceType=c["voiceType"],
            referenceImageUrl=c.get("referenceImageUrl"),
            locked=c.get("locked", False),
            createdAt=c["createdAt"],
        )
        for c in characters
    ]


@router.get("/{character_id}", response_model=CharacterResponse)
async def get_character(character_id: str):
    """Get a specific character"""
    character = await character_registry.get_character(character_id)
    if not character:
        raise HTTPException(status_code=404, detail="Character not found")
    
    # Convert relative image URL to full URL
    image_url = character.get("referenceImageUrl")
    if image_url and image_url.startswith("/media/"):
        image_url = f"http://localhost:8000{image_url}"
    elif image_url and not image_url.startswith("http"):
        image_url = f"http://localhost:8000/media/characters/{character_id}.jpg"
    
    character_response = CharacterResponse(**character)
    if image_url:
        character_response.referenceImageUrl = image_url
    
    return character_response


@router.post("/", response_model=CharacterResponse)
async def create_character(character: CharacterCreate):
    """Create a new character"""
    character_id = str(uuid.uuid4())
    now = datetime.now().isoformat()

    character_data = {
        "id": character_id,
        "name": character.name,
        "gender": character.gender,
        "ageGroup": character.ageGroup,
        "role": character.role,
        "voiceType": character.voiceType,
        "locked": character.locked,
        "createdAt": now,
    }

    await character_registry.save_character(character_data)

    return CharacterResponse(**character_data)


@router.put("/{character_id}", response_model=CharacterResponse)
async def update_character(character_id: str, updates: CharacterUpdate):
    """Update a character"""
    character = await character_registry.get_character(character_id)
    if not character:
        raise HTTPException(status_code=404, detail="Character not found")

    update_dict = updates.dict(exclude_unset=True)
    character.update(update_dict)

    await character_registry.save_character(character)

    # Convert relative image URL to full URL
    image_url = character.get("referenceImageUrl")
    if image_url and image_url.startswith("/media/"):
        image_url = f"http://localhost:8000{image_url}"
    elif image_url and not image_url.startswith("http"):
        image_url = f"http://localhost:8000/media/characters/{character_id}.jpg"
    
    character_response = CharacterResponse(**character)
    if image_url:
        character_response.referenceImageUrl = image_url

    return character_response


@router.delete("/{character_id}")
async def delete_character(character_id: str):
    """Delete a character"""
    success = await character_registry.delete_character(character_id)
    if not success:
        raise HTTPException(status_code=404, detail="Character not found")

    # Delete associated image if exists
    image_path = f"media/characters/{character_id}.jpg"
    if os.path.exists(image_path):
        os.remove(image_path)

    return {"message": "Character deleted"}


@router.post("/{character_id}/image", response_model=CharacterResponse)
async def upload_character_image(character_id: str, file: UploadFile = File(...)):
    """Upload reference image for a character"""
    character = await character_registry.get_character(character_id)
    if not character:
        raise HTTPException(status_code=404, detail="Character not found")

    # Save image
    os.makedirs("media/characters", exist_ok=True)
    file_path = f"media/characters/{character_id}.jpg"

    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    # Update character with image URL (full URL for frontend access)
    image_url = f"http://localhost:8000/media/characters/{character_id}.jpg"
    character["referenceImageUrl"] = image_url
    await character_registry.save_character(character)

    return CharacterResponse(**character)
