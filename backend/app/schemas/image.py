from pydantic import BaseModel, Field
from datetime import datetime
from typing import Literal


class GenerateRequest(BaseModel):
    prompt: str = Field(..., min_length=1, max_length=500, description="キャラクターの説明（日本語可）")
    style: Literal["anime", "realistic", "fantasy", "cyberpunk", "chibi"] = Field(
        default="anime", description="画像スタイル"
    )
    width: int = Field(default=512, ge=256, le=1024, multiple_of=64)
    height: int = Field(default=512, ge=256, le=1024, multiple_of=64)
    steps: int = Field(default=20, ge=10, le=50)
    guidance_scale: float = Field(default=7.5, ge=1.0, le=20.0)
    seed: int | None = Field(default=None, description="再現性のためのシード値")


class GenerateResponse(BaseModel):
    id: int
    original_prompt: str
    enhanced_prompt: str
    negative_prompt: str
    image_url: str
    width: int
    height: int
    seed: int | None
    created_at: datetime

    class Config:
        from_attributes = True


class HistoryItem(BaseModel):
    id: int
    original_prompt: str
    enhanced_prompt: str
    style: str
    image_url: str
    width: int
    height: int
    created_at: datetime

    class Config:
        from_attributes = True


class UserCreate(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    email: str
    password: str = Field(..., min_length=8)


class UserLogin(BaseModel):
    username: str
    password: str


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class UserResponse(BaseModel):
    id: int
    username: str
    email: str
    is_active: bool

    class Config:
        from_attributes = True
