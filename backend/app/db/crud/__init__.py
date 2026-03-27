from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc
from app.models.user import User, ImageGeneration
from app.core.security import get_password_hash, verify_password


async def get_user_by_username(db: AsyncSession, username: str) -> User | None:
    result = await db.execute(select(User).where(User.username == username))
    return result.scalar_one_or_none()


async def get_user_by_email(db: AsyncSession, email: str) -> User | None:
    result = await db.execute(select(User).where(User.email == email))
    return result.scalar_one_or_none()


async def create_user(db: AsyncSession, username: str, email: str, password: str) -> User:
    user = User(
        username=username,
        email=email,
        hashed_password=get_password_hash(password),
    )
    db.add(user)
    await db.flush()
    await db.refresh(user)
    return user


async def authenticate_user(db: AsyncSession, username: str, password: str) -> User | None:
    user = await get_user_by_username(db, username)
    if user and verify_password(password, user.hashed_password):
        return user
    return None


async def create_generation(
    db: AsyncSession,
    user_id: int | None,
    original_prompt: str,
    enhanced_prompt: str,
    negative_prompt: str,
    style: str,
    image_url: str,
    width: int,
    height: int,
    steps: int,
    guidance_scale: float,
    seed: int | None,
) -> ImageGeneration:
    generation = ImageGeneration(
        user_id=user_id,
        original_prompt=original_prompt,
        enhanced_prompt=enhanced_prompt,
        negative_prompt=negative_prompt,
        style=style,
        image_url=image_url,
        width=width,
        height=height,
        steps=steps,
        guidance_scale=guidance_scale,
        seed=seed,
    )
    db.add(generation)
    await db.flush()
    await db.refresh(generation)
    return generation


async def get_user_generations(
    db: AsyncSession, user_id: int, limit: int = 20, offset: int = 0
) -> list[ImageGeneration]:
    result = await db.execute(
        select(ImageGeneration)
        .where(ImageGeneration.user_id == user_id)
        .order_by(desc(ImageGeneration.created_at))
        .limit(limit)
        .offset(offset)
    )
    return list(result.scalars().all())


async def get_recent_generations(db: AsyncSession, limit: int = 20) -> list[ImageGeneration]:
    result = await db.execute(
        select(ImageGeneration)
        .order_by(desc(ImageGeneration.created_at))
        .limit(limit)
    )
    return list(result.scalars().all())
