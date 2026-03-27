from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from app.schemas.image import HistoryItem
from app.db.session import get_db
from app.db.crud import get_user_generations, get_recent_generations
from app.api.deps import get_current_user, get_optional_user
from app.models.user import User

router = APIRouter()


@router.get("/history/me", response_model=list[HistoryItem])
async def get_my_history(
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """ログイン中ユーザーの生成履歴を取得"""
    return await get_user_generations(db, current_user.id, limit, offset)


@router.get("/history/recent", response_model=list[HistoryItem])
async def get_recent_history(
    limit: int = Query(default=20, ge=1, le=50),
    db: AsyncSession = Depends(get_db),
    _: User | None = Depends(get_optional_user),
):
    """最近の生成履歴を取得（ゲストも閲覧可能）"""
    return await get_recent_generations(db, limit)
