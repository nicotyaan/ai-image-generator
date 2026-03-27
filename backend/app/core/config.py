from pydantic_settings import BaseSettings
from typing import Literal


class Settings(BaseSettings):
    APP_NAME: str = "AI Image Generator"
    DEBUG: bool = False
    API_V1_STR: str = "/api/v1"

    # セキュリティ
    SECRET_KEY: str = "change-this-secret-key-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24  # 24時間

    # データベース
    DATABASE_URL: str = "sqlite+aiosqlite:///./ai_image_generator.db"

    # OpenAI (LLM用)
    OPENAI_API_KEY: str = ""
    OPENAI_MODEL: str = "gpt-4o-mini"

    # 画像生成バックエンド: "local" or "stability_api"
    DIFFUSION_BACKEND: Literal["local", "stability_api"] = "local"

    # ローカルモデル設定
    LOCAL_MODEL_ID: str = "andite/anything-v4.0"  # アニメキャラ特化モデル
    MODEL_CACHE_DIR: str = "./models"
    DEVICE: str = "cuda"  # "cuda" or "cpu"

    # Stability AI API (バックエンドが "stability_api" の場合)
    STABILITY_API_KEY: str = ""
    STABILITY_API_HOST: str = "https://api.stability.ai"

    # ストレージ
    STORAGE_BACKEND: Literal["local", "s3"] = "local"
    LOCAL_STORAGE_PATH: str = "./generated_images"
    AWS_BUCKET_NAME: str = ""
    AWS_ACCESS_KEY_ID: str = ""
    AWS_SECRET_ACCESS_KEY: str = ""
    AWS_REGION: str = "ap-northeast-1"

    # CORS
    CORS_ORIGINS: list[str] = ["http://localhost:3000"]

    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
