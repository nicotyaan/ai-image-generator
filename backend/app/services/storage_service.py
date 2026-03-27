"""
ストレージサービス: 生成画像をローカルまたはS3に保存
"""
import io
import uuid
import os
from datetime import datetime
from PIL import Image
from app.core.config import settings
from app.utils.logger import setup_logger

logger = setup_logger(__name__)


class StorageService:
    def __init__(self):
        if settings.STORAGE_BACKEND == "local":
            os.makedirs(settings.LOCAL_STORAGE_PATH, exist_ok=True)

    def _generate_filename(self) -> str:
        date_str = datetime.utcnow().strftime("%Y%m%d")
        unique_id = str(uuid.uuid4())[:8]
        return f"{date_str}_{unique_id}.png"

    async def save_image(self, image: Image.Image) -> str:
        """
        画像を保存し、アクセス可能なURLを返す。
        """
        if settings.STORAGE_BACKEND == "s3":
            return await self._save_to_s3(image)
        else:
            return await self._save_to_local(image)

    async def _save_to_local(self, image: Image.Image) -> str:
        filename = self._generate_filename()
        filepath = os.path.join(settings.LOCAL_STORAGE_PATH, filename)

        image.save(filepath, format="PNG", optimize=True)
        logger.info(f"画像をローカルに保存: {filepath}")

        return f"/images/{filename}"

    async def _save_to_s3(self, image: Image.Image) -> str:
        import boto3

        filename = self._generate_filename()
        s3_key = f"generated/{filename}"

        buffer = io.BytesIO()
        image.save(buffer, format="PNG")
        buffer.seek(0)

        s3 = boto3.client(
            "s3",
            aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
            aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY,
            region_name=settings.AWS_REGION,
        )
        s3.upload_fileobj(
            buffer,
            settings.AWS_BUCKET_NAME,
            s3_key,
            ExtraArgs={"ContentType": "image/png", "ACL": "public-read"},
        )

        url = f"https://{settings.AWS_BUCKET_NAME}.s3.{settings.AWS_REGION}.amazonaws.com/{s3_key}"
        logger.info(f"画像をS3に保存: {url}")
        return url


storage_service = StorageService()
