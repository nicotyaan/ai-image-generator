from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import os

from app.core.config import settings
from app.db.session import init_db
from app.api.routes import generate, auth, history
from app.utils.logger import setup_logger

logger = setup_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("サーバー起動中...")
    await init_db()
    os.makedirs(settings.LOCAL_STORAGE_PATH, exist_ok=True)
    logger.info(f"データベース初期化完了 | ストレージ: {settings.STORAGE_BACKEND}")
    yield
    logger.info("サーバーシャットダウン")


app = FastAPI(
    title=settings.APP_NAME,
    description="LLM連携テキスト→キャラクター画像生成API",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 生成画像を静的ファイルとして配信
if os.path.exists(settings.LOCAL_STORAGE_PATH):
    app.mount("/images", StaticFiles(directory=settings.LOCAL_STORAGE_PATH), name="images")

# ルーター登録
app.include_router(generate.router, prefix=settings.API_V1_STR, tags=["generate"])
app.include_router(auth.router, prefix=f"{settings.API_V1_STR}/auth", tags=["auth"])
app.include_router(history.router, prefix=settings.API_V1_STR, tags=["history"])


@app.get("/health")
async def health_check():
    return {"status": "ok", "app": settings.APP_NAME}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=settings.DEBUG)
