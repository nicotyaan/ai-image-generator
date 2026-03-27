from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.schemas.image import UserCreate, UserLogin, Token, UserResponse
from app.db.session import get_db
from app.db.crud import authenticate_user, create_user, get_user_by_username, get_user_by_email
from app.core.security import create_access_token
from app.api.deps import get_current_user
from app.models.user import User

router = APIRouter()


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register(user_data: UserCreate, db: AsyncSession = Depends(get_db)):
    """新規ユーザー登録"""
    if await get_user_by_username(db, user_data.username):
        raise HTTPException(status_code=400, detail="このユーザー名は既に使用されています")
    if await get_user_by_email(db, user_data.email):
        raise HTTPException(status_code=400, detail="このメールアドレスは既に使用されています")

    user = await create_user(db, user_data.username, user_data.email, user_data.password)
    return user


@router.post("/login", response_model=Token)
async def login(credentials: UserLogin, db: AsyncSession = Depends(get_db)):
    """ログインしてJWTトークンを取得"""
    user = await authenticate_user(db, credentials.username, credentials.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="ユーザー名またはパスワードが間違っています",
        )
    access_token = create_access_token(subject=user.username)
    return Token(access_token=access_token)


@router.get("/me", response_model=UserResponse)
async def get_me(current_user: User = Depends(get_current_user)):
    """ログイン中のユーザー情報を取得"""
    return current_user
